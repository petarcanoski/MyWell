from fastapi import APIRouter, HTTPException, Query, Depends

from app.schemas.assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    AssistantHistoryResponse,
    AssistantMessage,
)
from app.services import assistant_service
from app.api.deps import get_current_user_id
from app.core.config import settings

router = APIRouter()


@router.get("/overview")
def assistant_overview() -> dict[str, str]:
    return {"message": "AI assistant module is ready. Use /chat and /history endpoints."}


@router.post("/chat", response_model=AssistantChatResponse)
def chat(req: AssistantChatRequest, user_id: str = Depends(get_current_user_id)):
    # user_id is resolved from the auth token
    if not req.message:
        raise HTTPException(status_code=400, detail="message is required")

    resp = assistant_service.generate_response(user_id, req.message)
    return AssistantChatResponse(
        id=resp["id"], role=resp["role"], message=resp["message"], created_at=resp["created_at"]
    )


@router.get("/history", response_model=AssistantHistoryResponse)
def history(limit: int = Query(100, ge=1, le=500), user_id: str = Depends(get_current_user_id)):
    # Return the authenticated user's assistant history (chronological)
    msgs = assistant_service.get_history(user_id, limit=limit)
    messages = [
        AssistantMessage(
            id=m["id"],
            user_id=m["user_id"],
            role=m["role"],
            message=m["message"],
            created_at=m["created_at"],
        )
        for m in msgs
    ]
    return AssistantHistoryResponse(messages=messages)



@router.get("/debug")
def debug(user_id: str = Depends(get_current_user_id)) -> dict:
    """Development-only diagnostic endpoint returning DB path and table counts.

    Only allowed when APP_ENV is not 'production'.
    """
    if settings.app_env == "production":
        raise HTTPException(status_code=403, detail="Not allowed in production")

    from app.services.db import DB_PATH, connect

    with connect() as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        tables = [r[0] for r in rows]
        counts = {}
        for t in tables:
            try:
                cnt = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
            except Exception:
                cnt = None
            counts[t] = cnt

    return {"db_path": str(DB_PATH), "tables": tables, "counts": counts}


