from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user_id
from app.schemas.mood import MoodCheckIn, MoodResponse, MoodHistoryResponse
from app.services import mood_service

router = APIRouter()


@router.post("/check-in", response_model=MoodResponse, status_code=status.HTTP_201_CREATED)
def create_mood_check_in(
    payload: MoodCheckIn,
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> MoodResponse:
    """Create a new mood check-in for the current user."""
    return mood_service.create_mood(
        user_id=current_user_id,
        mood=payload.mood,
        notes=payload.notes,
    )


@router.get("/today", response_model=MoodResponse | None)
def get_today_mood(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> MoodResponse | None:
    """Get today's mood check-in (if exists)."""
    return mood_service.get_today_mood(current_user_id)


@router.get("/history", response_model=MoodHistoryResponse)
def get_mood_history(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
    days: int = 30,
) -> MoodHistoryResponse:
    """Get mood history for the current user (last N days, default 30)."""
    entries = mood_service.get_user_mood_history(current_user_id, days=days)
    stats = mood_service.get_mood_statistics(current_user_id)

    return MoodHistoryResponse(
        total_entries=stats["total_entries"],
        average_mood=stats["average_mood"],
        last_7_day_average=stats["last_7_day_average"],
        entries=entries,
    )


@router.get("/stats")
def get_mood_stats(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> dict:
    """Get mood statistics including averages and today's mood."""
    stats = mood_service.get_mood_statistics(current_user_id)
    return {
        "total_entries": stats["total_entries"],
        "average_mood": round(stats["average_mood"], 2),
        "last_7_day_average": round(stats["last_7_day_average"], 2) if stats["last_7_day_average"] else None,
        "today_mood": stats["today_mood"],
    }
