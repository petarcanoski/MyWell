from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class AssistantMessage(BaseModel):
    id: str
    user_id: str
    role: str = Field(..., description="user | assistant | system")
    message: str
    created_at: datetime


class AssistantChatRequest(BaseModel):
    # The active user is resolved from the Authorization token; only the message
    # is required in the request body to avoid trusting a client-provided user_id.
    message: str


class AssistantChatResponse(BaseModel):
    id: str
    role: str
    message: str
    created_at: datetime
    evidence: list[dict[str, Optional[str]]] = Field(default_factory=list)


class AssistantHistoryResponse(BaseModel):
    messages: list[AssistantMessage]

