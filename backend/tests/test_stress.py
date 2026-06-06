from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def _create_auth_token() -> str:
    email = f"stress-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"

    register_response = client.post(
        "/api/v1/auth/register",
        json={"name": "Stress User", "email": email, "password": password},
    )
    assert register_response.status_code == 201

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    return login_response.json()["accessToken"]


def test_stress_assessment_flow() -> None:
    token = _create_auth_token()
    headers = {"Authorization": f"Bearer {token}"}

    assess_response = client.post(
        "/api/v1/stress/assess",
        json={"answers": [4, 5, 4, 4, 5]},
        headers=headers,
    )
    assert assess_response.status_code == 201
    assessment = assess_response.json()
    assert assessment["score"] == 22
    assert assessment["level"] == "high"
    assert len(assessment["actions"]) >= 1

    latest_response = client.get("/api/v1/stress/latest", headers=headers)
    assert latest_response.status_code == 200
    latest = latest_response.json()
    assert latest["id"] == assessment["id"]

    history_response = client.get("/api/v1/stress/history?limit=10", headers=headers)
    assert history_response.status_code == 200
    history = history_response.json()
    assert history["total_assessments"] >= 1
    assert history["latest_level"] == "high"
    assert len(history["entries"]) >= 1


def test_stress_assessment_requires_authentication() -> None:
    response = client.post("/api/v1/stress/assess", json={"answers": [1, 1, 1, 1, 1]})
    assert response.status_code == 401

