from datetime import datetime, timezone

from sqlalchemy import select

from core.records import need
from domain.weight_windows_model import weight_windows
from domain.window_scores_model import window_scores


def record_score(conn, window_code, score, code=None):
    previous = conn.execute(select(window_scores).where(
        window_scores.c.window_code == window_code)).mappings().first()
    if previous is not None:
        conn.execute(window_scores.update().where(
            window_scores.c.window_code == window_code).values(
            score=score, scored_at=datetime.now(timezone.utc)))
    else:
        conn.execute(window_scores.insert().values(
            code=code or f'SC-{window_code}', window_code=window_code, score=score,
            scored_at=datetime.now(timezone.utc)))
    return dict(conn.execute(select(window_scores).where(
        window_scores.c.window_code == window_code)).mappings().first())


def score_window(conn, data):
    exists = conn.execute(select(weight_windows.c.code).where(
        weight_windows.c.code == data.window_code)).first()
    need(exists is not None, f'找不到 {data.window_code}')
    previous = conn.execute(select(window_scores).where(
        window_scores.c.window_code == data.window_code)).mappings().first()
    if previous is not None:
        need(previous['code'] == data.code, f'{data.window_code} 已由 {previous["code"]} 判分')
    return record_score(conn, data.window_code, data.score, code=data.code)
