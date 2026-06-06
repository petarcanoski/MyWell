"""HBSC Dashboard service that aggregates mood, stress, and habit data."""

from datetime import UTC, datetime, timedelta
import statistics

from app.schemas.hbsc import DashboardCategory, DashboardPoint, HBSCDashboardResponse
from app.services.db import connect, initialize_schema
from app.services.mood_service import get_user_mood_history
from app.services.stress_service import get_user_assessments
from app.services.habits_service import get_user_habit_entries


def get_dashboard_data(
    user_id: str,
    age: int | None,
    gender: str | None,
    days: int = 30,
) -> HBSCDashboardResponse:
    """
    Aggregate mood, stress, and habit data into a dashboard response.

    Returns data suitable for visualization with categories for:
    - Mood (1-10 scale)
    - Stress (0-100 percentage)
    - Sleep (hours)
    - Screen Time (minutes)
    - Activity (minutes)
    """
    initialize_schema()

    # Fetch mood data
    mood_entries = get_user_mood_history(user_id, days=days)
    mood_data = sorted(
        [
            DashboardPoint(
                date=entry.created_at.date().isoformat(),
                value=float(entry.mood),
            )
            for entry in mood_entries
        ],
        key=lambda x: x.date,
    )

    # Fetch stress data
    stress_entries = get_user_assessments(user_id, days=days)
    stress_data = sorted(
        [
            DashboardPoint(
                date=entry["created_at"].split("T")[0] if isinstance(entry["created_at"], str) else entry["created_at"].isoformat().split("T")[0],
                value=float(entry["percentage"]),
            )
            for entry in stress_entries
        ],
        key=lambda x: x.date,
    )

    # Fetch habit data
    habit_entries = get_user_habit_entries(user_id, days=days)

    # Aggregate sleep data
    sleep_data = sorted(
        [
            DashboardPoint(
                date=entry["entry_date"] if isinstance(entry["entry_date"], str) else entry["entry_date"].isoformat(),
                value=float(entry["sleep_hours"]),
            )
            for entry in habit_entries
        ],
        key=lambda x: x.date,
    )

    # Aggregate screen time data
    screen_time_data = sorted(
        [
            DashboardPoint(
                date=entry["entry_date"] if isinstance(entry["entry_date"], str) else entry["entry_date"].isoformat(),
                value=float(entry["screen_time_minutes"]),
            )
            for entry in habit_entries
        ],
        key=lambda x: x.date,
    )

    # Aggregate activity data
    activity_data = sorted(
        [
            DashboardPoint(
                date=entry["entry_date"] if isinstance(entry["entry_date"], str) else entry["entry_date"].isoformat(),
                value=float(entry["activity_minutes"]),
            )
            for entry in habit_entries
        ],
        key=lambda x: x.date,
    )

    # Calculate statistics
    def calc_stats(data: list[DashboardPoint]) -> tuple[float | None, float | None, float | None]:
        values = [p.value for p in data]
        if not values:
            return None, None, None
        avg = sum(values) / len(values)
        return avg, min(values), max(values)

    categories = []

    # Add mood category
    if mood_data:
        avg, mn, mx = calc_stats(mood_data)
        categories.append(DashboardCategory(
            name="mood",
            data=mood_data,
            average=avg,
            min=mn,
            max=mx,
        ))

    # Add stress category
    if stress_data:
        avg, mn, mx = calc_stats(stress_data)
        categories.append(DashboardCategory(
            name="stress",
            data=stress_data,
            average=avg,
            min=mn,
            max=mx,
        ))

    # Add sleep category
    if sleep_data:
        avg, mn, mx = calc_stats(sleep_data)
        categories.append(DashboardCategory(
            name="sleep",
            data=sleep_data,
            average=avg,
            min=mn,
            max=mx,
        ))

    # Add screen time category
    if screen_time_data:
        avg, mn, mx = calc_stats(screen_time_data)
        categories.append(DashboardCategory(
            name="screen_time",
            data=screen_time_data,
            average=avg,
            min=mn,
            max=mx,
        ))

    # Add activity category
    if activity_data:
        avg, mn, mx = calc_stats(activity_data)
        categories.append(DashboardCategory(
            name="activity",
            data=activity_data,
            average=avg,
            min=mn,
            max=mx,
        ))

    # Calculate summary statistics
    summary = {}
    for category in categories:
        if category.average is not None:
            summary[f"{category.name}_avg"] = round(category.average, 2)

    return HBSCDashboardResponse(
        user_id=user_id,
        age=age,
        gender=gender,
        period_days=days,
        categories=categories,
        summary=summary,
    )

