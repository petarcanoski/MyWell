"""HBSC (Health Behaviour in School-aged Children) Dashboard schemas."""

from pydantic import BaseModel, Field


class DashboardPoint(BaseModel):
    """A single data point for dashboard visualization."""
    date: str  # ISO format date
    value: float
    label: str | None = None


class DashboardCategory(BaseModel):
    """A category of data for dashboard (e.g., stress, sleep, etc)."""
    name: str  # e.g., "stress", "sleep", "screen_time", "activity"
    data: list[DashboardPoint]
    average: float | None = None
    min: float | None = None
    max: float | None = None


class HBSCDashboardResponse(BaseModel):
    """Complete HBSC dashboard data for visualization."""
    user_id: str
    age: int | None
    gender: str | None
    period_days: int = Field(default=30, description="Number of days of data")
    categories: list[DashboardCategory]
    summary: dict[str, float] = Field(default_factory=dict)


class DashboardFilterRequest(BaseModel):
    """Filter options for dashboard queries."""
    days: int = Field(default=30, ge=7, le=365, description="Number of past days to include")
    age_min: int | None = Field(None, ge=10, le=25)
    age_max: int | None = Field(None, ge=10, le=25)
    gender: str | None = Field(None, pattern="^(male|female|other|prefer_not_to_say)$")

