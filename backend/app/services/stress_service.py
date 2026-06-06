"""Stress assessment service persisted in SQLite."""

from datetime import UTC, datetime, timedelta
import json
from typing import Literal, TypedDict
from uuid import uuid4

from app.schemas.stress import StressAssessmentResponse, StressHistoryResponse
from app.services.db import connect, initialize_schema

StressLevel = Literal["low", "moderate", "high"]


class StressAssessmentRecord(TypedDict):
    id: str
    user_id: str
    score: int
    max_score: int
    percentage: float
    level: StressLevel
    recommendation: str
    actions: list[str]
    created_at: datetime

def _calculate_level(score: int, max_score: int) -> StressLevel:
    percentage = (score / max_score) * 100
    if percentage <= 40:
        return "low"
    if percentage <= 70:
        return "moderate"
    return "high"


def _recommendation_for_level(level: StressLevel) -> tuple[str, list[str]]:
    if level == "low":
        return (
            "Your stress level looks low right now. Keep protecting your routine and sleep.",
            [
                "Keep a consistent bedtime this week.",
                "Take at least one short outdoor break daily.",
                "Keep using activities that help you feel calm.",
            ],
        )

    if level == "moderate":
        return (
            "Your stress level is moderate. Small daily resets can make a big difference.",
            [
                "Try 3-5 minutes of deep breathing after school.",
                "Reduce screen time at least 30 minutes before bed.",
                "Break homework into smaller tasks with short breaks.",
            ],
        )

    return (
        "Your stress level is high. It is important to ask for support and use calming strategies.",
        [
            "Talk to a trusted adult (parent, teacher, counselor) today.",
            "Use a grounding exercise (5 things you see, 4 feel, 3 hear).",
            "Take a short pause from social media and focus on rest.",
        ],
    )


def create_assessment(user_id: str, answers: list[int]) -> StressAssessmentResponse:
    initialize_schema()
    score = sum(answers)
    max_score = len(answers) * 5
    percentage = round((score / max_score) * 100, 2)
    level = _calculate_level(score, max_score)
    recommendation, actions = _recommendation_for_level(level)

    assessment: StressAssessmentRecord = {
        "id": str(uuid4()),
        "user_id": user_id,
        "score": score,
        "max_score": max_score,
        "percentage": percentage,
        "level": level,
        "recommendation": recommendation,
        "actions": actions,
        "created_at": datetime.now(UTC),
    }

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO stress_assessments (
                id, user_id, score, max_score, percentage, level, recommendation, actions_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                assessment["id"],
                assessment["user_id"],
                assessment["score"],
                assessment["max_score"],
                assessment["percentage"],
                assessment["level"],
                assessment["recommendation"],
                json.dumps(assessment["actions"]),
                assessment["created_at"].isoformat(),
            ),
        )
        conn.commit()

    return StressAssessmentResponse(**assessment)


def get_latest_assessment(user_id: str) -> StressAssessmentResponse | None:
    initialize_schema()
    with connect() as conn:
        row = conn.execute(
            """
            SELECT id, user_id, score, max_score, percentage, level, recommendation, actions_json, created_at
            FROM stress_assessments
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 1
            """,
            (user_id,),
        ).fetchone()

    if not row:
        return None

    return StressAssessmentResponse(
        id=row["id"],
        user_id=row["user_id"],
        score=row["score"],
        max_score=row["max_score"],
        percentage=row["percentage"],
        level=row["level"],
        recommendation=row["recommendation"],
        actions=json.loads(row["actions_json"]),
        created_at=datetime.fromisoformat(row["created_at"]),
    )


def get_assessment_history(user_id: str, limit: int = 10) -> StressHistoryResponse:
    initialize_schema()
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, score, max_score, percentage, level, recommendation, actions_json, created_at
            FROM stress_assessments
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
            """,
            (user_id, limit),
        ).fetchall()

        total_row = conn.execute(
            "SELECT COUNT(*) AS total_count FROM stress_assessments WHERE user_id = ?",
            (user_id,),
        ).fetchone()

        avg_row = conn.execute(
            "SELECT AVG(score) AS avg_score FROM stress_assessments WHERE user_id = ?",
            (user_id,),
        ).fetchone()

    limited_entries = [
        StressAssessmentResponse(
            id=row["id"],
            user_id=row["user_id"],
            score=row["score"],
            max_score=row["max_score"],
            percentage=row["percentage"],
            level=row["level"],
            recommendation=row["recommendation"],
            actions=json.loads(row["actions_json"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )
        for row in rows
    ]

    average_score = 0.0
    latest_level = None
    if total_row and total_row["total_count"]:
        average_score = round(float(avg_row["avg_score"] or 0.0), 2)
        latest_level = limited_entries[0].level if limited_entries else None

    return StressHistoryResponse(
        total_assessments=int(total_row["total_count"] or 0),
        average_score=average_score,
        latest_level=latest_level,
        entries=limited_entries,
    )

def get_user_assessments(user_id: str, days: int = 30) -> list[dict]:
    """Get all stress assessments for a user in the past N days."""
    initialize_schema()
    cutoff_date = datetime.now(UTC) - timedelta(days=days)

    with connect() as conn:
        rows = conn.execute(
            """
            SELECT id, user_id, score, max_score, percentage, level, recommendation, actions_json, created_at
            FROM stress_assessments
            WHERE user_id = ? AND created_at >= ?
            ORDER BY created_at ASC
            """,
            (user_id, cutoff_date.isoformat()),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "user_id": row["user_id"],
            "score": row["score"],
            "max_score": row["max_score"],
            "percentage": row["percentage"],
            "level": row["level"],
            "recommendation": row["recommendation"],
            "actions": json.loads(row["actions_json"]),
            "created_at": row["created_at"],  # Keep as string
        }
        for row in rows
    ]
