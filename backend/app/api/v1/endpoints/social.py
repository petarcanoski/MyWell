from fastapi import APIRouter, Depends, HTTPException, Query

from app.schemas.social import PositivityPostRequest, PositivityPostResponse, PositivityWallResponse, VoteRequest
from app.services import social_service
from app.api.deps import get_current_user_id

router = APIRouter()


@router.get("/overview")
def social_overview() -> dict[str, str]:
    return {"message": "Social module - Anonymous positivity wall with youth-safe moderation."}


@router.post("/wall/post", response_model=PositivityPostResponse)
def post_to_wall(
    req: PositivityPostRequest,
    user_id: str = Depends(get_current_user_id),
) -> PositivityPostResponse:
    """Post an anonymous message to the positivity wall (authenticated user, anonymous post)."""
    return social_service.create_post(user_id, req.message, emoji=req.emoji)


@router.get("/wall/feed", response_model=PositivityWallResponse)
def get_wall_feed(
    limit: int = Query(50, ge=1, le=200, description="Number of posts to return"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    safe_only: bool = Query(True, description="Only return moderation-approved posts"),
) -> PositivityWallResponse:
    """Get the positivity wall feed (no authentication required - anonymous viewing)."""
    return social_service.get_wall_feed(limit=limit, offset=offset, safe_only=safe_only)


@router.post("/wall/vote/{post_id}", response_model=PositivityPostResponse)
def vote_on_post(
    post_id: str,
    req: VoteRequest,
    user_id: str = Depends(get_current_user_id),
) -> PositivityPostResponse:
    """Upvote or downvote a post on the positivity wall."""
    if req.vote_type == "upvote":
        post = social_service.upvote_post(post_id)
    else:
        post = social_service.downvote_post(post_id)

    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    return post
