from sqlalchemy import Boolean, CheckConstraint, Column, DateTime, Float, ForeignKey, Integer, String, Table, UniqueConstraint

from core.db import metadata


sampling_sheets = Table('sampling_sheets', metadata,
    Column('code', String(64), primary_key=True),
    Column('gauge', String(160), ForeignKey('roof_gauges.code'), nullable=False),
    Column('shift', String(160), nullable=False),
    Column('created_at', DateTime, nullable=False),
    Column('handed_over_at', DateTime),
    UniqueConstraint('gauge', 'shift', name='uq_sampling_sheets_gauge_shift'),
)


sampling_items = Table('sampling_items', metadata,
    Column('sheet_code', String(64), ForeignKey('sampling_sheets.code'), primary_key=True),
    Column('window_code', String(64), ForeignKey('weight_windows.code'), primary_key=True, unique=True),
    Column('score', Float, nullable=False),
    Column('bucket', String(16), nullable=False),
    Column('position', Integer, nullable=False),
    Column('state', String(160), nullable=False),
    Column('claimed_by', String(160)),
    Column('claimed_at', DateTime),
    Column('bird_drop', Boolean),
    Column('submitted_at', DateTime),
    CheckConstraint('position >= 1'),
)
