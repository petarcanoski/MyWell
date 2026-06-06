from datetime import datetime

from pydantic import BaseModel, Field


class MoodCheckIn(BaseModel):
    """Request model for daily mood check-in."""
    mood: int = Field(..., ge=1, le=10, description="Mood scale from 1 (worst) to 10 (best)")
    notes: str | None = Field(None, max_length=500, description="Optional notes about mood")


class MoodResponse(BaseModel):
    """Response model for a single mood entry."""
    id: str
    user_id: str
    mood: int
    notes: str | None
    created_at: datetime


class MoodHistoryResponse(BaseModel):
    """Response model for mood history with statistics."""
    total_entries: int
    average_mood: float
    last_7_day_average: float | None
    entries: list[MoodResponse]


# Keep old names for backward compatibility if needed
MoodEntryCreate = MoodCheckIn
MoodEntryResponse = MoodResponse

