"""Mood service persisted in SQLite."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

from app.schemas.mood import MoodResponse
from app.services.db import connect, initialize_schema


def _row_to_mood(row) -> MoodResponse:
    return MoodResponse(
        id=row["id"],
        user_id=row["user_id"],
        mood=row["mood"],
        notes=row["notes"],
        created_at=datetime.fromisoformat(row["created_at"]),
    )


def create_mood(user_id: str, mood: int, notes: str | None = None) -> MoodResponse:
    initialize_schema()
    mood_id = str(uuid4())
    created_at = datetime.now(UTC)

    with connect() as conn:
        conn.execute(
            "INSERT INTO mood_entries (id, user_id, mood, notes, created_at) VALUES (?, ?, ?, ?, ?)",
            (mood_id, user_id, mood, notes, created_at.isoformat()),
        )
        conn.commit()

    return MoodResponse(id=mood_id, user_id=user_id, mood=mood, notes=notes, created_at=created_at)


def get_user_mood_history(user_id: str, days: int = 30) -> list[MoodResponse]:
    initialize_schema()
    cutoff_date = datetime.now(UTC) - timedelta(days=days)

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, mood, notes, created_at
            FROM mood_entries
            WHERE user_id = ? AND created_at >= ?
            ORDER BY created_at DESC
            """,
            (user_id, cutoff_date.isoformat()),
        ).fetchall()

    return [_row_to_mood(row) for row in rows]


def get_today_mood(user_id: str) -> MoodResponse | None:
    initialize_schema()
    today_start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)

    with connect() as conn:
        row = conn.execute(
            """
            SELECT id, user_id, mood, notes, created_at
            FROM mood_entries
            WHERE user_id = ? AND created_at >= ? AND created_at < ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (user_id, today_start.isoformat(), today_end.isoformat()),
        ).fetchone()

    return _row_to_mood(row) if row else None


def calculate_average_mood(entries: list[MoodResponse]) -> float:
    if not entries:
        return 0.0
    return sum(e.mood for e in entries) / len(entries)


def get_mood_statistics(user_id: str) -> dict:
    all_history = get_user_mood_history(user_id, days=30)
    last_7_days = [e for e in all_history if e.created_at >= datetime.now(UTC) - timedelta(days=7)]

    return {
        "total_entries": len(all_history),
        "average_mood": calculate_average_mood(all_history),
        "last_7_day_average": calculate_average_mood(last_7_days) if last_7_days else None,
        "today_mood": get_today_mood(user_id),
    }

