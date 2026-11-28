from typing import Annotated

from pydantic import BaseModel, ConfigDict, StringConstraints, field_validator


Gauge = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
Shift = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
SheetCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
WindowCode = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]


def blank_to_none(value):
    return value or None


class OpenSheet(BaseModel):
    model_config = ConfigDict(extra='forbid')
    gauge: Gauge
    shift: Shift
    code: SheetCode | None = None

    _blank = field_validator('code', mode='before')(blank_to_none)


class ClaimWindow(BaseModel):
    model_config = ConfigDict(extra='forbid')
    sheet_code: SheetCode
    window_code: WindowCode | None = None

    _blank = field_validator('window_code', mode='before')(blank_to_none)


class RecordBirdDrop(BaseModel):
    model_config = ConfigDict(extra='forbid')
    sheet_code: SheetCode
    window_code: WindowCode
    bird_drop: bool


class HandoverSheet(BaseModel):
    model_config = ConfigDict(extra='forbid')
    sheet_code: SheetCode | None = None
    gauge: Gauge | None = None
    shift: Shift | None = None

    _blank = field_validator('sheet_code', 'gauge', 'shift', mode='before')(blank_to_none)
