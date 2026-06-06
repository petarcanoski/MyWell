from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user_id
from app.schemas.gamification import AwardXpRequest, AwardXpResponse, DailyChallengeResponse, UserProgressResponse
from app.services import gamification_service

router = APIRouter()


@router.get("/progress", response_model=UserProgressResponse)
def get_progress(current_user_id: Annotated[str, Depends(get_current_user_id)]) -> UserProgressResponse:
    """Get current user gamification progress including XP, level, and badges."""
    return gamification_service.get_progress(current_user_id)


@router.get("/challenge/today", response_model=DailyChallengeResponse)
def get_today_challenge(current_user_id: Annotated[str, Depends(get_current_user_id)]) -> DailyChallengeResponse:
    """Get today's daily challenge and completion status."""
    return gamification_service.get_daily_challenge(current_user_id)


@router.post("/award", response_model=AwardXpResponse)
def award_xp(
    payload: AwardXpRequest,
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> AwardXpResponse:
    """Award XP for a supported wellbeing action."""
    return gamification_service.award_xp(current_user_id, payload.action)

