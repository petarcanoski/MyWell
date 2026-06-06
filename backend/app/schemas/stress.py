from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, field_validator


class StressAssessmentRequest(BaseModel):
    answers: list[int] = Field(min_length=5, max_length=5)

    @field_validator("answers")
    @classmethod
    def validate_answers_range(cls, value: list[int]) -> list[int]:
        if any(answer < 1 or answer > 5 for answer in value):
            raise ValueError("Each answer must be between 1 and 5")
        return value


class StressAssessmentResponse(BaseModel):
    id: str
    user_id: str
    score: int
    max_score: int
    percentage: float
    level: Literal["low", "moderate", "high"]
    recommendation: str
    actions: list[str]
    created_at: datetime


class StressHistoryResponse(BaseModel):
    total_assessments: int
    average_score: float
    latest_level: Literal["low", "moderate", "high"] | None
    entries: list[StressAssessmentResponse]

