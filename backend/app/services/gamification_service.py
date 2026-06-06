"""Gamification service persisted in SQLite."""

from datetime import date
import json
from typing import TypedDict

from app.schemas.gamification import (
    ActionType,
    AwardXpResponse,
    BadgeResponse,
    DailyChallengeResponse,
    UserProgressResponse,
)
from app.services.db import connect, initialize_schema


class UserGameData(TypedDict):
    xp: int
    streak_days: int
    last_active_date: date | None
    last_daily_login_award: date | None
    unlocked_badge_ids: set[str]
    completed_challenge_dates: set[date]


class BadgeDef(TypedDict):
    id: str
    title: str
    description: str
    icon: str
    xp_required: int


BADGES: list[BadgeDef] = [
    {"id": "starter", "title": "Starter", "description": "Earn your first 50 XP", "icon": "🌱", "xp_required": 50},
    {"id": "consistent", "title": "Consistent", "description": "Reach 150 XP", "icon": "🔥", "xp_required": 150},
    {"id": "rising_star", "title": "Rising Star", "description": "Reach 300 XP", "icon": "⭐", "xp_required": 300},
    {"id": "wellbeing_hero", "title": "Wellbeing Hero", "description": "Reach 600 XP", "icon": "🏆", "xp_required": 600},
]

ACTION_XP: dict[ActionType, int] = {
    "daily_login": 10,
    "mood_checkin": 20,
    "stress_assessment": 25,
    "habit_checkin": 30,
    "challenge_complete": 40,
}

def _initial_user_data() -> UserGameData:
    return {
        "xp": 0,
        "streak_days": 0,
        "last_active_date": None,
        "last_daily_login_award": None,
        "unlocked_badge_ids": set(),
        "completed_challenge_dates": set(),
    }


def _xp_for_level(level: int) -> int:
    return level * 100


def _current_level(xp: int) -> int:
    return (xp // 100) + 1


def _badge_responses(unlocked_ids: set[str]) -> list[BadgeResponse]:
    return [
        BadgeResponse(
            id=badge["id"],
            title=badge["title"],
            description=badge["description"],
            icon=badge["icon"],
            unlocked=badge["id"] in unlocked_ids,
        )
        for badge in BADGES
    ]


def _load_user_data(user_id: str) -> UserGameData:
    initialize_schema()
    with connect() as conn:
        row = conn.execute(
            """
            SELECT user_id, xp, streak_days, last_active_date, last_daily_login_award,
                   unlocked_badge_ids_json, completed_challenge_dates_json
            FROM gamification_state
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

    if not row:
        return _initial_user_data()

    return UserGameData(
        xp=row["xp"],
        streak_days=row["streak_days"],
        last_active_date=date.fromisoformat(row["last_active_date"]) if row["last_active_date"] else None,
        last_daily_login_award=date.fromisoformat(row["last_daily_login_award"]) if row["last_daily_login_award"] else None,
        unlocked_badge_ids=set(json.loads(row["unlocked_badge_ids_json"])),
        completed_challenge_dates={date.fromisoformat(item) for item in json.loads(row["completed_challenge_dates_json"])},
    )


def _save_user_data(user_id: str, user_data: UserGameData) -> None:
    initialize_schema()
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO gamification_state (
                user_id, xp, streak_days, last_active_date, last_daily_login_award,
                unlocked_badge_ids_json, completed_challenge_dates_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                xp = excluded.xp,
                streak_days = excluded.streak_days,
                last_active_date = excluded.last_active_date,
                last_daily_login_award = excluded.last_daily_login_award,
                unlocked_badge_ids_json = excluded.unlocked_badge_ids_json,
                completed_challenge_dates_json = excluded.completed_challenge_dates_json
            """,
            (
                user_id,
                user_data["xp"],
                user_data["streak_days"],
                user_data["last_active_date"].isoformat() if user_data["last_active_date"] else None,
                user_data["last_daily_login_award"].isoformat() if user_data["last_daily_login_award"] else None,
                json.dumps(sorted(user_data["unlocked_badge_ids"])),
                json.dumps(sorted(date_item.isoformat() for date_item in user_data["completed_challenge_dates"])),
            ),
        )
        conn.commit()


def _unlock_badges(user_data: UserGameData) -> list[BadgeResponse]:
    newly_unlocked: list[BadgeResponse] = []
    for badge in BADGES:
        if user_data["xp"] >= badge["xp_required"] and badge["id"] not in user_data["unlocked_badge_ids"]:
            user_data["unlocked_badge_ids"].add(badge["id"])
            newly_unlocked.append(
                BadgeResponse(
                    id=badge["id"],
                    title=badge["title"],
                    description=badge["description"],
                    icon=badge["icon"],
                    unlocked=True,
                )
            )
    return newly_unlocked


def _update_streak(user_data: UserGameData, today: date) -> None:
    last_active = user_data["last_active_date"]
    if last_active is None:
        user_data["streak_days"] = 1
    elif last_active == today:
        pass
    elif today.toordinal() - last_active.toordinal() == 1:
        user_data["streak_days"] += 1
    else:
        user_data["streak_days"] = 1

    user_data["last_active_date"] = today


def _daily_challenge_for_date(challenge_date: date) -> DailyChallengeResponse:
    challenge_index = challenge_date.toordinal() % 3
    variants = [
        ("mood_today", "Mood Check Champion", "Complete a mood check-in today."),
        ("hydrate_focus", "Hydration Hero", "Log at least 6 glasses of water today."),
        ("calm_mind", "Calm Mind", "Complete one stress assessment today."),
    ]
    challenge_id, title, description = variants[challenge_index]
    return DailyChallengeResponse(
        id=challenge_id,
        title=title,
        description=description,
        xp_reward=ACTION_XP["challenge_complete"],
        date=challenge_date,
        completed=False,
    )


def get_progress(user_id: str) -> UserProgressResponse:
    user_data = _load_user_data(user_id)
    level = _current_level(user_data["xp"])
    next_level_target = _xp_for_level(level)
    prev_level_target = _xp_for_level(level - 1)
    current_segment = max(1, next_level_target - prev_level_target)
    progress_percent = ((user_data["xp"] - prev_level_target) / current_segment) * 100

    return UserProgressResponse(
        xp=user_data["xp"],
        level=level,
        streak_days=user_data["streak_days"],
        xp_to_next_level=max(0, next_level_target - user_data["xp"]),
        progress_percent=round(max(0, min(progress_percent, 100)), 2),
        badges=_badge_responses(user_data["unlocked_badge_ids"]),
    )


def get_daily_challenge(user_id: str) -> DailyChallengeResponse:
    today = date.today()
    user_data = _load_user_data(user_id)
    challenge = _daily_challenge_for_date(today)
    challenge.completed = today in user_data["completed_challenge_dates"]
    return challenge


def award_xp(user_id: str, action: ActionType) -> AwardXpResponse:
    today = date.today()
    user_data = _load_user_data(user_id)

    if action == "daily_login" and user_data["last_daily_login_award"] == today:
        return AwardXpResponse(
            awarded_xp=0,
            total_xp=user_data["xp"],
            level=_current_level(user_data["xp"]),
            newly_unlocked_badges=[],
            message="Daily login XP already claimed today.",
        )

    if action == "challenge_complete" and today in user_data["completed_challenge_dates"]:
        return AwardXpResponse(
            awarded_xp=0,
            total_xp=user_data["xp"],
            level=_current_level(user_data["xp"]),
            newly_unlocked_badges=[],
            message="Daily challenge already completed today.",
        )

    _update_streak(user_data, today)

    awarded_xp = ACTION_XP[action]
    user_data["xp"] += awarded_xp

    if action == "daily_login":
        user_data["last_daily_login_award"] = today

    if action == "challenge_complete":
        user_data["completed_challenge_dates"].add(today)

    newly_unlocked_badges = _unlock_badges(user_data)
    _save_user_data(user_id, user_data)

    return AwardXpResponse(
        awarded_xp=awarded_xp,
        total_xp=user_data["xp"],
        level=_current_level(user_data["xp"]),
        newly_unlocked_badges=newly_unlocked_badges,
        message="XP awarded successfully!",
    )

