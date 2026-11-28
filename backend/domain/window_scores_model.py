from sqlalchemy import Column, DateTime, Float, ForeignKey, String, Table

from core.db import metadata


window_scores = Table('window_scores', metadata,
    Column('code', String(64), primary_key=True),
    Column('window_code', String(64), ForeignKey('weight_windows.code'), nullable=False, unique=True),
    Column('score', Float, nullable=False),
    Column('scored_at', DateTime, nullable=False),
)
