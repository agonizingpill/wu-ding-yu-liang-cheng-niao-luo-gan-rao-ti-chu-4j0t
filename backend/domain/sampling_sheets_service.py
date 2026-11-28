from datetime import datetime, timezone
from random import SystemRandom
from uuid import uuid4

from sqlalchemy import and_, select
from sqlalchemy.exc import IntegrityError

from core.records import get, need
from domain.artifact_flags_model import artifact_flags
from domain.roof_gauges_model import roof_gauges
from domain.sampling_sheets_model import sampling_items, sampling_sheets
from domain.weight_windows_model import weight_windows
from domain.window_scores_model import window_scores

TOP_COUNT = 6
RANDOM_COUNT = 4
SHEET_SIZE = TOP_COUNT + RANDOM_COUNT
PENDING = '待领'
CLAIMED = '已领'
SUBMITTED = '已交'


def _now():
    return datetime.now(timezone.utc)


def _item(conn, sheet_code, window_code, lock=False):
    query = select(sampling_items).where(and_(
        sampling_items.c.sheet_code == sheet_code,
        sampling_items.c.window_code == window_code,
    ))
    if lock:
        query = query.with_for_update()
    return conn.execute(query).mappings().first()


def _items(conn, sheet_code):
    rows = conn.execute(select(sampling_items)
        .where(sampling_items.c.sheet_code == sheet_code)
        .order_by(sampling_items.c.position)).mappings()
    return [dict(row) for row in rows]


def _sheet(conn, sheet_code):
    row = get(conn, sampling_sheets, sheet_code)
    row['items'] = _items(conn, sheet_code)
    return row


def _scores(conn, gauge):
    rows = conn.execute(select(window_scores.c.window_code, window_scores.c.score)
        .join(weight_windows, weight_windows.c.code == window_scores.c.window_code)
        .where(weight_windows.c.gauge == gauge)).mappings()
    scores = {row['window_code']: row['score'] for row in rows}
    flagged = conn.execute(select(artifact_flags.c.window_code, artifact_flags.c.score)
        .join(weight_windows, weight_windows.c.code == artifact_flags.c.window_code)
        .where(weight_windows.c.gauge == gauge)).mappings()
    for row in flagged:
        scores.setdefault(row['window_code'], row['score'])
    return scores


def _candidates(conn, gauge):
    scores = _scores(conn, gauge)
    used = {row['window_code'] for row in conn.execute(select(sampling_items.c.window_code)).mappings()}
    return [(code, score) for code, score in scores.items() if code not in used]


def open_sheet(conn, user, data):
    gauge = get(conn, roof_gauges, data.gauge, lock=True)
    existing = conn.execute(select(sampling_sheets).where(and_(
        sampling_sheets.c.gauge == gauge['code'],
        sampling_sheets.c.shift == data.shift))).mappings().first()
    if existing is not None:
        return _sheet(conn, existing['code'])
    candidates = _candidates(conn, gauge['code'])
    need(len(candidates) >= SHEET_SIZE, f'候选窗不足 {SHEET_SIZE} 窗，待后续判分后重试')
    top = sorted(candidates, key=lambda item: (-item[1], item[0]))[:TOP_COUNT]
    chosen = {code for code, _ in top}
    rest = sorted((item for item in candidates if item[0] not in chosen), key=lambda item: item[0])
    picked = SystemRandom().sample(rest, RANDOM_COUNT)
    code = data.code or f'SAMPLE-{uuid4().hex[:12]}'
    try:
        with conn.begin_nested():
            conn.execute(sampling_sheets.insert().values(
                code=code, gauge=gauge['code'], shift=data.shift, created_at=_now()))
            for position, (window_code, score) in enumerate(top + picked, start=1):
                conn.execute(sampling_items.insert().values(
                    sheet_code=code, window_code=window_code, score=round(float(score), 4),
                    bucket='top' if position <= TOP_COUNT else 'random',
                    position=position, state=PENDING))
    except IntegrityError:
        stored = conn.execute(select(sampling_sheets).where(and_(
            sampling_sheets.c.gauge == gauge['code'],
            sampling_sheets.c.shift == data.shift))).mappings().first()
        need(stored is not None, '开单冲突，请刷新后重试')
        return _sheet(conn, stored['code'])
    return _sheet(conn, code)


def claim_window(conn, user, data):
    sheet = get(conn, sampling_sheets, data.sheet_code, lock=True)
    query = select(sampling_items.c.window_code).where(
        sampling_items.c.sheet_code == sheet['code'], sampling_items.c.state == PENDING)
    if data.window_code:
        query = query.where(sampling_items.c.window_code == data.window_code)
    query = query.order_by(sampling_items.c.position)
    for candidate in [row['window_code'] for row in conn.execute(query).mappings()]:
        if data.window_code and candidate != data.window_code:
            continue
        taken = conn.execute(sampling_items.update().where(and_(
            sampling_items.c.sheet_code == sheet['code'],
            sampling_items.c.window_code == candidate,
            sampling_items.c.state == PENDING,
        )).values(state=CLAIMED, claimed_by=user['sub'], claimed_at=_now()))
        if taken.rowcount:
            return dict(_item(conn, sheet['code'], candidate))
    if data.window_code:
        existing = _item(conn, sheet['code'], data.window_code)
        need(existing is not None, f'抽查单 {sheet["code"]} 中没有 {data.window_code}')
        need(False, '该窗已被领取或已交卷，不能再派单')
    need(False, '该单暂无可领取的窗')


def record_bird_drop(conn, user, data):
    sheet = get(conn, sampling_sheets, data.sheet_code, lock=True)
    item = _item(conn, sheet['code'], data.window_code, lock=True)
    need(item is not None, f'抽查单 {sheet["code"]} 中没有 {data.window_code}')
    need(item['state'] != SUBMITTED, '该窗已交卷')
    need(item['state'] == CLAIMED and item['claimed_by'] == user['sub'],
         '该窗不在你名下，补交退回（交班收回的窗需重新领取）')
    conn.execute(sampling_items.update().where(and_(
        sampling_items.c.sheet_code == sheet['code'],
        sampling_items.c.window_code == data.window_code,
    )).values(state=SUBMITTED, bird_drop=data.bird_drop, submitted_at=_now()))
    return dict(_item(conn, sheet['code'], data.window_code))


def handover(conn, user, data):
    if data.sheet_code:
        sheet = get(conn, sampling_sheets, data.sheet_code, lock=True)
    elif data.gauge and data.shift:
        found = conn.execute(select(sampling_sheets).where(and_(
            sampling_sheets.c.gauge == data.gauge,
            sampling_sheets.c.shift == data.shift)).with_for_update()).mappings().first()
        need(found is not None, f'找不到 {data.gauge} 班次 {data.shift} 的抽查单')
        sheet = dict(found)
    else:
        need(False, '需指定抽查单编号，或秤架与班次')
    conn.execute(sampling_items.update().where(and_(
        sampling_items.c.sheet_code == sheet['code'],
        sampling_items.c.state == CLAIMED,
        sampling_items.c.submitted_at.is_(None),
    )).values(state=PENDING, claimed_by=None, claimed_at=None))
    conn.execute(sampling_sheets.update().where(sampling_sheets.c.code == sheet['code'])
        .values(handed_over_at=_now()))
    return _sheet(conn, sheet['code'])


def list_items(conn, sheet_code=None):
    query = select(*sampling_items.c, sampling_sheets.c.gauge, sampling_sheets.c.shift).join(
        sampling_sheets, sampling_sheets.c.code == sampling_items.c.sheet_code)
    if sheet_code:
        query = query.where(sampling_items.c.sheet_code == sheet_code)
    query = query.order_by(sampling_items.c.sheet_code, sampling_items.c.position)
    return [dict(row) for row in conn.execute(query).mappings()]


def list_sheets(conn):
    sheets = [dict(row) for row in conn.execute(
        select(sampling_sheets).order_by(sampling_sheets.c.code)).mappings()]
    for sheet in sheets:
        items = _items(conn, sheet['code'])
        sheet['items'] = items
        sheet['n_windows'] = len(items)
        sheet['n_pending'] = sum(1 for x in items if x['state'] == PENDING)
        sheet['n_claimed'] = sum(1 for x in items if x['state'] == CLAIMED)
        sheet['n_submitted'] = sum(1 for x in items if x['state'] == SUBMITTED)
        sheet['n_bird'] = sum(1 for x in items if x['bird_drop'] is True)
    return sheets
