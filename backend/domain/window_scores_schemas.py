from typing import Annotated

from pydantic import BaseModel, ConfigDict, FiniteFloat, StringConstraints


class ScoreWindow(BaseModel):
    model_config = ConfigDict(extra='forbid')
    code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
    window_code: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=64)]
    score: FiniteFloat
