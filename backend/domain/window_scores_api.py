from fastapi import APIRouter, Depends

from core.auth import actor, allow
from core.audit import record
from core.db import transaction
from core.records import scan
from domain import window_scores_service as service
from domain.window_scores_model import window_scores
from domain.window_scores_schemas import ScoreWindow

router = APIRouter()


@router.get('/window_scores')
def list_window_scores(user=Depends(actor)):
    with transaction() as conn:
        return scan(conn, window_scores)


@router.post('/window_scores/score-window')
def score_window(data: ScoreWindow, user=Depends(actor)):
    allow(user, ('operator', 'reviewer'))
    with transaction() as conn:
        output = service.score_window(conn, data)
        record(conn, user, 'window_scores.score_window')
        return output
