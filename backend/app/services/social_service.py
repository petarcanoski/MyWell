"""Social service for positivity wall and community support features."""

from datetime import UTC, datetime
from uuid import uuid4
import re

from app.schemas.social import PositivityPostResponse, PositivityWallResponse
from app.services.db import connect, initialize_schema


# Content moderation: words/patterns to filter for youth safety
MODERATION_KEYWORDS = [
    r'\b(suicide|kill\s+(?:myself|yourself|myself|self))\b',
    r'\b(self\s*harm|cut\s+(?:myself|yourself|self))\b',
    r'\b(hate\s+(?:you|myself|yourself))\b',
]

BANNED_WORDS = [
    'abuse', 'violence', 'illegal', 'drugs', 'alcohol', 'sexual',
    'hate', 'racist', 'sexist', 'bullying', 'harassment'
]


def is_content_safe(message: str) -> bool:
    """
    Check if message is safe for youth audience.
    Returns True if safe, False if content flags moderation concerns.
    """
    text_lower = message.lower()

    # Check moderation keywords (high severity)
    for pattern in MODERATION_KEYWORDS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return False

    # Check banned words
    for word in BANNED_WORDS:
        if re.search(r'\b' + word + r'\b', text_lower):
            return False

    return True


def create_post(user_id: str, message: str, emoji: str | None = None) -> PositivityPostResponse:
    """Create a new post on the positivity wall (anonymous)."""
    initialize_schema()

    post_id = str(uuid4())
    created_at = datetime.now(UTC)
    is_safe = is_content_safe(message)

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO social_posts (
                id, user_id, message, emoji, upvotes, downvotes, is_safe, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (post_id, user_id, message, emoji, 0, 0, is_safe, created_at.isoformat()),
        )
        conn.commit()

    return PositivityPostResponse(
        id=post_id,
        message=message,
        emoji=emoji,
        upvotes=0,
        downvotes=0,
        created_at=created_at,
        is_safe=is_safe,
    )


def get_wall_feed(limit: int = 50, offset: int = 0, safe_only: bool = True) -> PositivityWallResponse:
    """Get the positivity wall feed (anonymous - no user_id)."""
    initialize_schema()

    safety_filter = "WHERE is_safe = TRUE" if safe_only else ""

    with connect() as conn:
        # Get total count
        total_row = conn.execute(
            f"SELECT COUNT(*) as count FROM social_posts {safety_filter}"
        ).fetchone()
        total = int(total_row["count"]) if total_row else 0

        # Get paginated posts (ordered by upvotes, then recent)
        rows = conn.execute(
            f"""
            SELECT id, message, emoji, upvotes, downvotes, is_safe, created_at
            FROM social_posts
            {safety_filter}
            ORDER BY upvotes DESC, created_at DESC
            LIMIT ? OFFSET ?
            """,
            (limit, offset),
        ).fetchall()

    posts = []
    for row in rows:
        posts.append(
            PositivityPostResponse(
                id=row["id"],
                message=row["message"],
                emoji=row["emoji"],
                upvotes=row["upvotes"],
                downvotes=row["downvotes"],
                created_at=datetime.fromisoformat(row["created_at"]),
                is_safe=bool(row["is_safe"]),
            )
        )

    return PositivityWallResponse(total_posts=total, posts=posts)


def upvote_post(post_id: str) -> PositivityPostResponse | None:
    """Upvote a post on the positivity wall."""
    initialize_schema()

    with connect() as conn:
        conn.execute(
            "UPDATE social_posts SET upvotes = upvotes + 1 WHERE id = ?",
            (post_id,),
        )
        conn.commit()

        row = conn.execute(
            "SELECT id, message, emoji, upvotes, downvotes, is_safe, created_at FROM social_posts WHERE id = ?",
            (post_id,),
        ).fetchone()

    if not row:
        return None

    return PositivityPostResponse(
        id=row["id"],
        message=row["message"],
        emoji=row["emoji"],
        upvotes=row["upvotes"],
        downvotes=row["downvotes"],
        created_at=datetime.fromisoformat(row["created_at"]),
        is_safe=bool(row["is_safe"]),
    )


def downvote_post(post_id: str) -> PositivityPostResponse | None:
    """Downvote a post on the positivity wall."""
    initialize_schema()

    with connect() as conn:
        conn.execute(
            "UPDATE social_posts SET downvotes = downvotes + 1 WHERE id = ?",
            (post_id,),
        )
        conn.commit()

        row = conn.execute(
            "SELECT id, message, emoji, upvotes, downvotes, is_safe, created_at FROM social_posts WHERE id = ?",
            (post_id,),
        ).fetchone()

    if not row:
        return None

    return PositivityPostResponse(
        id=row["id"],
        message=row["message"],
        emoji=row["emoji"],
        upvotes=row["upvotes"],
        downvotes=row["downvotes"],
        created_at=datetime.fromisoformat(row["created_at"]),
        is_safe=bool(row["is_safe"]),
    )

