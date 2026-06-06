from datetime import date
from typing import Literal

from pydantic import BaseModel, Field


ActionType = Literal["daily_login", "mood_checkin", "stress_assessment", "habit_checkin", "challenge_complete"]


class AwardXpRequest(BaseModel):
    action: ActionType


class BadgeResponse(BaseModel):
    id: str
    title: str
    description: str
    icon: str
    unlocked: bool


class DailyChallengeResponse(BaseModel):
    id: str
    title: str
    description: str
    xp_reward: int
    date: date
    completed: bool


class UserProgressResponse(BaseModel):
    xp: int
    level: int
    streak_days: int
    xp_to_next_level: int
    progress_percent: float = Field(ge=0, le=100)
    badges: list[BadgeResponse]


class AwardXpResponse(BaseModel):
    awarded_xp: int
    total_xp: int
    level: int
    newly_unlocked_badges: list[BadgeResponse]
    message: str

