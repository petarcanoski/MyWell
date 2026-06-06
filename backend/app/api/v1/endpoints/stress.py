from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user_id
from app.schemas.stress import StressAssessmentRequest, StressAssessmentResponse, StressHistoryResponse
from app.services import stress_service

router = APIRouter()


@router.post("/assess", response_model=StressAssessmentResponse, status_code=status.HTTP_201_CREATED)
def assess_stress(
    payload: StressAssessmentRequest,
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> StressAssessmentResponse:
    """Run stress assessment, calculate score, and store result for the current user."""
    return stress_service.create_assessment(current_user_id, payload.answers)


@router.get("/latest", response_model=StressAssessmentResponse | None)
def get_latest_stress_assessment(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
) -> StressAssessmentResponse | None:
    """Return latest stress assessment for the current user, if available."""
    return stress_service.get_latest_assessment(current_user_id)


@router.get("/history", response_model=StressHistoryResponse)
def get_stress_assessment_history(
    current_user_id: Annotated[str, Depends(get_current_user_id)],
    limit: int = 10,
) -> StressHistoryResponse:
    """Return stress assessment history and summary statistics for the current user."""
    safe_limit = max(1, min(limit, 50))
    return stress_service.get_assessment_history(current_user_id, limit=safe_limit)

