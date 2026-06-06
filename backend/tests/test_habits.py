from datetime import date
from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers() -> dict[str, str]:
    email = f"habits-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    register = client.post(
        "/api/v1/auth/register",
        json={"name": "Habits User", "email": email, "password": password},
    )
    assert register.status_code == 201

    login = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200
    token = login.json()["accessToken"]

    return {"Authorization": f"Bearer {token}"}


def test_habits_checkin_history_and_stats() -> None:
    headers = _auth_headers()

    today_payload = {
        "sleep_hours": 8,
        "water_glasses": 6,
        "activity_minutes": 45,
        "screen_time_minutes": 130,
    }
    create_today = client.post("/api/v1/habits/check-in", json=today_payload, headers=headers)
    assert create_today.status_code == 201
    today_data = create_today.json()
    assert today_data["sleep_hours"] == 8

    yesterday = date.fromordinal(date.today().toordinal() - 1).isoformat()
    yesterday_payload = {
        "date": yesterday,
        "sleep_hours": 7,
        "water_glasses": 8,
        "activity_minutes": 30,
        "screen_time_minutes": 160,
    }
    create_yesterday = client.post("/api/v1/habits/check-in", json=yesterday_payload, headers=headers)
    assert create_yesterday.status_code == 201

    today_response = client.get("/api/v1/habits/today", headers=headers)
    assert today_response.status_code == 200
    assert today_response.json()["date"] == date.today().isoformat()

    history_response = client.get("/api/v1/habits/history?days=30", headers=headers)
    assert history_response.status_code == 200
    history = history_response.json()
    assert history["total_entries"] == 2
    assert len(history["entries"]) == 2

    stats_response = client.get("/api/v1/habits/stats", headers=headers)
    assert stats_response.status_code == 200
    stats = stats_response.json()
    assert stats["total_entries"] == 2
    assert stats["current_streak_days"] >= 1
    assert stats["longest_streak_days"] >= 1


def test_habits_requires_auth() -> None:
    response = client.get("/api/v1/habits/stats")
    assert response.status_code == 401

