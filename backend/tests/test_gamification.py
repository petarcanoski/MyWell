from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _auth_headers() -> dict[str, str]:
    email = f"game-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    register = client.post(
        "/api/v1/auth/register",
        json={"name": "Game User", "email": email, "password": password},
    )
    assert register.status_code == 201

    login = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert login.status_code == 200

    token = login.json()["accessToken"]
    return {"Authorization": f"Bearer {token}"}


def test_gamification_progress_and_awards() -> None:
    headers = _auth_headers()

    progress_initial = client.get("/api/v1/gamification/progress", headers=headers)
    assert progress_initial.status_code == 200
    assert progress_initial.json()["xp"] == 0

    award_login = client.post(
        "/api/v1/gamification/award",
        json={"action": "daily_login"},
        headers=headers,
    )
    assert award_login.status_code == 200
    assert award_login.json()["awarded_xp"] == 10

    # Second daily login on the same day should not add XP.
    award_login_again = client.post(
        "/api/v1/gamification/award",
        json={"action": "daily_login"},
        headers=headers,
    )
    assert award_login_again.status_code == 200
    assert award_login_again.json()["awarded_xp"] == 0

    award_habit = client.post(
        "/api/v1/gamification/award",
        json={"action": "habit_checkin"},
        headers=headers,
    )
    assert award_habit.status_code == 200

    challenge = client.get("/api/v1/gamification/challenge/today", headers=headers)
    assert challenge.status_code == 200
    assert challenge.json()["completed"] is False

    complete_challenge = client.post(
        "/api/v1/gamification/award",
        json={"action": "challenge_complete"},
        headers=headers,
    )
    assert complete_challenge.status_code == 200
    assert complete_challenge.json()["awarded_xp"] == 40

    challenge_after = client.get("/api/v1/gamification/challenge/today", headers=headers)
    assert challenge_after.status_code == 200
    assert challenge_after.json()["completed"] is True

    progress_final = client.get("/api/v1/gamification/progress", headers=headers)
    assert progress_final.status_code == 200
    final_data = progress_final.json()
    assert final_data["xp"] >= 80
    assert final_data["level"] >= 1
    assert final_data["streak_days"] >= 1


def test_gamification_requires_authentication() -> None:
    response = client.get("/api/v1/gamification/progress")
    assert response.status_code == 401

