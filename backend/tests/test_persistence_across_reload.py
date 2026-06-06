import importlib
from uuid import uuid4

from fastapi.testclient import TestClient

from app import main as main_module


def _create_user(client: TestClient) -> tuple[str, str]:
    email = f"reload-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"
    response = client.post(
        "/api/v1/auth/register",
        json={"name": "Reload User", "email": email, "password": password},
    )
    assert response.status_code == 201
    return email, password


def _login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['accessToken']}"}


def test_feature_data_persists_across_app_reload() -> None:
    client = TestClient(main_module.app)
    email, password = _create_user(client)
    headers = _login_headers(client, email, password)

    mood_response = client.post(
        "/api/v1/mood/check-in",
        json={"mood": 8, "notes": "Feeling better after a walk"},
        headers=headers,
    )
    assert mood_response.status_code == 201

    stress_response = client.post(
        "/api/v1/stress/assess",
        json={"answers": [2, 2, 3, 2, 3]},
        headers=headers,
    )
    assert stress_response.status_code == 201

    habits_response = client.post(
        "/api/v1/habits/check-in",
        json={"sleep_hours": 8, "water_glasses": 7, "activity_minutes": 40, "screen_time_minutes": 110},
        headers=headers,
    )
    assert habits_response.status_code == 201

    gamification_response = client.post(
        "/api/v1/gamification/award",
        json={"action": "mood_checkin"},
        headers=headers,
    )
    assert gamification_response.status_code == 200

    reloaded_main = importlib.reload(main_module)
    fresh_client = TestClient(reloaded_main.app)
    fresh_headers = _login_headers(fresh_client, email, password)

    mood_history = fresh_client.get("/api/v1/mood/history?days=30", headers=fresh_headers)
    assert mood_history.status_code == 200
    assert mood_history.json()["total_entries"] >= 1

    stress_history = fresh_client.get("/api/v1/stress/history?limit=10", headers=fresh_headers)
    assert stress_history.status_code == 200
    assert stress_history.json()["total_assessments"] >= 1

    habits_stats = fresh_client.get("/api/v1/habits/stats", headers=fresh_headers)
    assert habits_stats.status_code == 200
    assert habits_stats.json()["total_entries"] >= 1

    progress = fresh_client.get("/api/v1/gamification/progress", headers=fresh_headers)
    assert progress.status_code == 200
    assert progress.json()["xp"] >= 20

