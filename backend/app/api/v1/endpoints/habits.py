from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user_id
from app.schemas.habits import (
    HabitCheckInRequest,
    HabitCheckInResponse,
    HabitHistoryResponse,
    HabitStatsResponse,
)
from app.services import habits_service

router = APIRouter()


@router.post("/check-in", response_model=HabitCheckInResponse, status_code=status.HTTP_201_CREATED)
def create_habit_check_in(
    payload: HabitCheckInRequest,
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> HabitCheckInResponse:
    """Create or update daily habit check-in for the current user."""
    checkin_date = payload.date or date.today()
    return habits_service.create_or_update_check_in(
        user_id=current_user_id,
        checkin_date=checkin_date,
        sleep_hours=payload.sleep_hours,
        water_glasses=payload.water_glasses,
        activity_minutes=payload.activity_minutes,
        screen_time_minutes=payload.screen_time_minutes,
    )


@router.get("/today", response_model=HabitCheckInResponse | None)
def get_today_habits(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> HabitCheckInResponse | None:
    """Get today's habits check-in if available."""
    return habits_service.get_today_check_in(current_user_id)


@router.get("/history", response_model=HabitHistoryResponse)
def get_habits_history(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
    days: int = 30,
) -> HabitHistoryResponse:
    """Get habits history and average metrics for the last N days."""
    safe_days = max(1, min(days, 365))
    return habits_service.get_history(current_user_id, safe_days)


@router.get("/stats", response_model=HabitStatsResponse)
def get_habits_stats(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> HabitStatsResponse:
    """Get habit streaks and latest entry for the current user."""
    return habits_service.get_stats(current_user_id)

