from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app
from app.core.config import settings
from app.services import assistant_service, habits_service, mood_service, stress_service

client = TestClient(app)


def test_assistant_chat_and_history_requires_auth_and_persists():
    # Register a user
    email = f"assistant-{uuid4().hex[:8]}@example.com"
    password = "TestPass123"
    name = "Assistant Tester"

    register_resp = client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert register_resp.status_code == 201

    # Login to get token
    login_resp = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["accessToken"]

    headers = {"Authorization": f"Bearer {token}"}

    # Call chat endpoint
    chat_resp = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "I'm feeling down today."},
    )
    assert chat_resp.status_code == 200
    chat_data = chat_resp.json()
    assert "id" in chat_data and chat_data["role"] == "assistant"
    assert "evidence" in chat_data
    if chat_data.get("evidence"):
        for item in chat_data["evidence"]:
            assert "text" in item
            assert "link" in item or item.get("link") is None

    # Get history and ensure two messages exist (user + assistant)
    history_resp = client.get(
        "/api/v1/assistant/history",
        headers=headers,
    )
    assert history_resp.status_code == 200
    msgs = history_resp.json()["messages"]
    # At least 2 messages: user and assistant
    assert len(msgs) >= 2
    roles = [m["role"] for m in msgs]
    assert "user" in roles and "assistant" in roles


def test_assistant_rejects_out_of_scope_questions_without_gemini(monkeypatch):
    monkeypatch.setattr(settings, "gemini_api_key", "fake-key")

    email = f"outscope-{uuid4().hex[:8]}@example.com"
    password = "TestPass123"
    register_resp = client.post(
        "/api/v1/auth/register",
        json={"name": "Out Scope User", "email": email, "password": password},
    )
    assert register_resp.status_code == 201
    user_id = register_resp.json()["id"]

    called = {"value": False}

    def fake_gemini(*args, **kwargs):
        called["value"] = True
        raise AssertionError("Gemini should not be called for out-of-scope questions")

    monkeypatch.setattr(assistant_service, "_call_gemini_chat", fake_gemini)

    result = assistant_service.generate_response(user_id, "Who is Donald Trump?")

    assert called["value"] is False
    assert result["role"] == "assistant"
    assert "no context" in result["message"].lower() or "don't have context" in result["message"].lower()


def test_assistant_builds_user_scoped_context_for_gemini(monkeypatch):
    email = f"context-{uuid4().hex[:8]}@example.com"
    password = "TestPass123"
    name = "Context Tester"

    register_resp = client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert register_resp.status_code == 201
    user_id = register_resp.json()["id"]

    mood_service.create_mood(user_id, 8, "Feeling okay")
    stress_service.create_assessment(user_id, [2, 2, 1, 3])
    habits_service.create_or_update_check_in(user_id, __import__("datetime").date.today(), 7.5, 6, 40, 90)

    captured = {}

    def fake_gemini(system_prompt: str, user_message: str) -> str:
        captured["system_prompt"] = system_prompt
        captured["user_message"] = user_message
        return "Gemini reply"

    monkeypatch.setattr(settings, "gemini_api_key", "fake-key")
    monkeypatch.setattr(assistant_service, "_call_gemini_chat", fake_gemini)

    result = assistant_service.generate_response(user_id, "I feel stressed about my exams and sleep")

    assert result["role"] == "assistant"
    assert result["message"] == "Gemini reply"
    assert result["evidence"]
    for item in result["evidence"]:
        assert "text" in item
        assert item.get("link") in ["/mood", "/stress", "/habits", None]
    assert captured["user_message"] == "I feel stressed about my exams and sleep"
    assert "[Retrieved Evidence]" in captured["system_prompt"]
    assert "Mood on" in captured["system_prompt"]
    assert "Stress on" in captured["system_prompt"]
    assert "Habits on" in captured["system_prompt"]
    assert "Donald Trump" not in captured["system_prompt"]


