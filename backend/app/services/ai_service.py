from app.core.config import settings


class AIService:
    def __init__(self) -> None:
        self.has_api_key = bool(settings.openai_api_key)

    def health(self) -> dict[str, str]:
        return {"openai": "configured" if self.has_api_key else "missing_api_key"}

