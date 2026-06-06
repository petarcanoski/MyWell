"""Social features schemas for positivity wall and community support."""

from pydantic import BaseModel, Field
from datetime import datetime


class PositivityPostRequest(BaseModel):
    """Request to post a message to the positivity wall."""
    message: str = Field(..., min_length=1, max_length=300, description="Encouragement message (max 300 chars)")
    emoji: str | None = Field(None, max_length=2, description="Optional emoji reaction")


class PositivityPostResponse(BaseModel):
    """Response model for a positivity post."""
    id: str
    message: str
    emoji: str | None
    upvotes: int = 0
    downvotes: int = 0
    created_at: datetime
    is_safe: bool = True


class PositivityWallResponse(BaseModel):
    """Response model for positivity wall feed."""
    total_posts: int
    posts: list[PositivityPostResponse]


class VoteRequest(BaseModel):
    """Request to upvote or downvote a post."""
    vote_type: str = Field(..., pattern="^(upvote|downvote)$")

