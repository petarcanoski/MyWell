"""Habits tracker service persisted in SQLite."""

from datetime import date
from typing import TypedDict
from uuid import uuid4

from app.schemas.habits import (
    HabitCheckInResponse,
    HabitHistoryResponse,
    HabitStatsResponse,
)
from app.services.db import connect, initialize_schema


class HabitRecord(TypedDict):
    id: str
    user_id: str
    date: date
    sleep_hours: float
    water_glasses: int
    activity_minutes: int
    screen_time_minutes: int


def _sort_by_date_desc(entries: list[HabitRecord]) -> list[HabitRecord]:
    return sorted(entries, key=lambda item: item["date"], reverse=True)


def _calculate_streak_days(entries: list[HabitRecord]) -> tuple[int, int]:
    if not entries:
        return 0, 0

    dates = sorted({entry["date"] for entry in entries}, reverse=True)
    today = date.today()

    # Current streak: start at today or yesterday (if today not checked yet).
    current_streak = 0
    if dates[0] in (today, date.fromordinal(today.toordinal() - 1)):
        expected = dates[0]
        for checkin_date in dates:
            if checkin_date == expected:
                current_streak += 1
                expected = date.fromordinal(expected.toordinal() - 1)
            else:
                break

    # Longest streak across entire dataset.
    longest_streak = 1
    running = 1
    for index in range(1, len(dates)):
        if dates[index - 1].toordinal() - dates[index].toordinal() == 1:
            running += 1
            longest_streak = max(longest_streak, running)
        else:
            running = 1

    return current_streak, longest_streak


def create_or_update_check_in(
    user_id: str,
    checkin_date: date,
    sleep_hours: float,
    water_glasses: int,
    activity_minutes: int,
    screen_time_minutes: int,
) -> HabitCheckInResponse:
    initialize_schema()
    record: HabitRecord = {
        "id": str(uuid4()),
        "user_id": user_id,
        "date": checkin_date,
        "sleep_hours": sleep_hours,
        "water_glasses": water_glasses,
        "activity_minutes": activity_minutes,
        "screen_time_minutes": screen_time_minutes,
    }

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO habit_entries (
                id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id, entry_date) DO UPDATE SET
                sleep_hours = excluded.sleep_hours,
                water_glasses = excluded.water_glasses,
                activity_minutes = excluded.activity_minutes,
                screen_time_minutes = excluded.screen_time_minutes
            """,
            (
                record["id"],
                record["user_id"],
                record["date"].isoformat(),
                record["sleep_hours"],
                record["water_glasses"],
                record["activity_minutes"],
                record["screen_time_minutes"],
            ),
        )
        conn.commit()

        row = conn.execute(
            """
            SELECT id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            FROM habit_entries
            WHERE user_id = ? AND entry_date = ?
            """,
            (user_id, checkin_date.isoformat()),
        ).fetchone()

    return HabitCheckInResponse(
        id=row["id"],
        user_id=row["user_id"],
        date=date.fromisoformat(row["entry_date"]),
        sleep_hours=row["sleep_hours"],
        water_glasses=row["water_glasses"],
        activity_minutes=row["activity_minutes"],
        screen_time_minutes=row["screen_time_minutes"],
    )


def get_today_check_in(user_id: str) -> HabitCheckInResponse | None:
    initialize_schema()
    today = date.today()
    with connect() as conn:
        row = conn.execute(
            """
            SELECT id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            FROM habit_entries
            WHERE user_id = ? AND entry_date = ?
            LIMIT 1
            """,
            (user_id, today.isoformat()),
        ).fetchone()

    if not row:
        return None

    return HabitCheckInResponse(
        id=row["id"],
        user_id=row["user_id"],
        date=date.fromisoformat(row["entry_date"]),
        sleep_hours=row["sleep_hours"],
        water_glasses=row["water_glasses"],
        activity_minutes=row["activity_minutes"],
        screen_time_minutes=row["screen_time_minutes"],
    )


def get_history(user_id: str, days: int = 30) -> HabitHistoryResponse:
    initialize_schema()
    cutoff = date.fromordinal(date.today().toordinal() - max(days, 1) + 1)

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            FROM habit_entries
            WHERE user_id = ? AND entry_date >= ?
            ORDER BY entry_date DESC
            """,
            (user_id, cutoff.isoformat()),
        ).fetchall()

    filtered: list[HabitRecord] = [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "date": date.fromisoformat(row["entry_date"]),
            "sleep_hours": row["sleep_hours"],
            "water_glasses": row["water_glasses"],
            "activity_minutes": row["activity_minutes"],
            "screen_time_minutes": row["screen_time_minutes"],
        }
        for row in rows
    ]

    total_entries = len(filtered)
    if total_entries == 0:
        return HabitHistoryResponse(
            total_entries=0,
            average_sleep_hours=0.0,
            average_water_glasses=0.0,
            average_activity_minutes=0.0,
            average_screen_time_minutes=0.0,
            entries=[],
        )

    return HabitHistoryResponse(
        total_entries=total_entries,
        average_sleep_hours=round(sum(item["sleep_hours"] for item in filtered) / total_entries, 2),
        average_water_glasses=round(sum(item["water_glasses"] for item in filtered) / total_entries, 2),
        average_activity_minutes=round(sum(item["activity_minutes"] for item in filtered) / total_entries, 2),
        average_screen_time_minutes=round(sum(item["screen_time_minutes"] for item in filtered) / total_entries, 2),
        entries=[HabitCheckInResponse(**item) for item in filtered],
    )


def get_stats(user_id: str) -> HabitStatsResponse:
    initialize_schema()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            FROM habit_entries
            WHERE user_id = ?
            ORDER BY entry_date DESC
            """,
            (user_id,),
        ).fetchall()

    sorted_entries: list[HabitRecord] = [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "date": date.fromisoformat(row["entry_date"]),
            "sleep_hours": row["sleep_hours"],
            "water_glasses": row["water_glasses"],
            "activity_minutes": row["activity_minutes"],
            "screen_time_minutes": row["screen_time_minutes"],
        }
        for row in rows
    ]

    current_streak, longest_streak = _calculate_streak_days(sorted_entries)
    latest = HabitCheckInResponse(**sorted_entries[0]) if sorted_entries else None

    return HabitStatsResponse(
        total_entries=len(sorted_entries),
        current_streak_days=current_streak,
        longest_streak_days=longest_streak if sorted_entries else 0,
        latest_entry=latest,
    )


def get_user_habit_entries(user_id: str, days: int = 30) -> list[HabitRecord]:
    """Get all habit entries for a user in the past N days."""
    initialize_schema()
    cutoff = date.fromordinal(date.today().toordinal() - max(days, 1) + 1)

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, entry_date, sleep_hours, water_glasses, activity_minutes, screen_time_minutes
            FROM habit_entries
            WHERE user_id = ? AND entry_date >= ?
            ORDER BY entry_date ASC
            """,
            (user_id, cutoff.isoformat()),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "entry_date": row["entry_date"],  # Keep as string
            "sleep_hours": row["sleep_hours"],
            "water_glasses": row["water_glasses"],
            "activity_minutes": row["activity_minutes"],
            "screen_time_minutes": row["screen_time_minutes"],
        }
        for row in rows
    ]
