from fastapi import APIRouter, Query, Depends, HTTPException

from app.schemas.hbsc import HBSCDashboardResponse
from app.services import hbsc_service
from app.api.deps import get_current_user_id
from app.services.user_store import get_user_by_id

router = APIRouter()


@router.get("/overview")
def hbsc_overview() -> dict[str, str]:
    return {"message": "HBSC analytics module - interactive health behavior dashboards."}


@router.get("/dashboard", response_model=HBSCDashboardResponse)
def get_dashboard(
    days: int = Query(30, ge=7, le=365),
    user_id: str = Depends(get_current_user_id),
) -> HBSCDashboardResponse:
    """Get personal dashboard with mood, stress, sleep, and activity visualizations."""
    user = get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return hbsc_service.get_dashboard_data(
        user_id=user_id,
        age=user.get("age"),
        gender=user.get("gender"),
        days=days,
    )

