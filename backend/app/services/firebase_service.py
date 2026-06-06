from app.core.config import settings


class FirebaseService:
    def __init__(self) -> None:
        self.project_id = settings.firebase_project_id

    def health(self) -> dict[str, str]:
        status = "configured" if self.project_id else "missing_project_id"
        return {"firebase": status}

