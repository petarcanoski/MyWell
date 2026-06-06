from datetime import date as Date

from pydantic import BaseModel, Field


class HabitCheckInRequest(BaseModel):
    date: Date | None = None
    sleep_hours: float = Field(ge=0, le=24)
    water_glasses: int = Field(ge=0, le=30)
    activity_minutes: int = Field(ge=0, le=600)
    screen_time_minutes: int = Field(ge=0, le=1440)


class HabitCheckInResponse(BaseModel):
    id: str
    user_id: str
    date: Date
    sleep_hours: float
    water_glasses: int
    activity_minutes: int
    screen_time_minutes: int


class HabitHistoryResponse(BaseModel):
    total_entries: int
    average_sleep_hours: float
    average_water_glasses: float
    average_activity_minutes: float
    average_screen_time_minutes: float
    entries: list[HabitCheckInResponse]


class HabitStatsResponse(BaseModel):
    total_entries: int
    current_streak_days: int
    longest_streak_days: int
    latest_entry: HabitCheckInResponse | None


