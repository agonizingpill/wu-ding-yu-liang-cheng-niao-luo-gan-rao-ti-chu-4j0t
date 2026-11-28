from fastapi import APIRouter, Depends

from core.auth import actor, allow
from core.audit import record
from core.db import transaction
from domain import sampling_sheets_service as service
from domain.sampling_sheets_schemas import ClaimWindow, HandoverSheet, OpenSheet, RecordBirdDrop

router = APIRouter()


@router.get('/sampling_sheets')
def list_sheets(user=Depends(actor)):
    with transaction() as conn:
        return service.list_sheets(conn)


@router.get('/sampling_sheets/items')
def list_items(sheet_code: str | None = None, user=Depends(actor)):
    with transaction() as conn:
        return service.list_items(conn, sheet_code)


@router.post('/sampling_sheets/open')
def open_sheet(data: OpenSheet, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.open_sheet(conn, user, data)
        record(conn, user, 'sampling_sheets.open')
        return output


@router.post('/sampling_sheets/claim')
def claim_window(data: ClaimWindow, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.claim_window(conn, user, data)
        record(conn, user, 'sampling_sheets.claim')
        return output


@router.post('/sampling_sheets/record-bird-drop')
def record_bird_drop(data: RecordBirdDrop, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.record_bird_drop(conn, user, data)
        record(conn, user, 'sampling_sheets.record_bird_drop')
        return output


@router.post('/sampling_sheets/handover')
def handover(data: HandoverSheet, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.handover(conn, user, data)
        record(conn, user, 'sampling_sheets.handover')
        return output
