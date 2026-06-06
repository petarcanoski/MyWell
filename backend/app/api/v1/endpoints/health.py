from fastapi import APIRouter, HTTPException

from app.core.config import settings
from app.services.db import get_database_status, probe_postgres_connection

router = APIRouter()


@router.get("/health")
def healthcheck() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/debug/db")
def debug_db() -> dict:
    if settings.app_env == "production":
        raise HTTPException(status_code=403, detail="Not allowed in production")

    status = get_database_status()
    probe = probe_postgres_connection()
    return {"status": status, "postgres_probe": probe}


