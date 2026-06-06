import importlib
import sqlite3
from uuid import uuid4

from fastapi.testclient import TestClient

from app import main as main_module
from app.services import user_store


def test_auth_persists_across_app_reload() -> None:
    email = f"persist-{uuid4().hex[:8]}@example.com"
    password = "StrongPass123"
    name = "Persistent User"

    client = TestClient(main_module.app)
    register_response = client.post(
        "/api/v1/auth/register",
        json={"name": name, "email": email, "password": password},
    )
    assert register_response.status_code == 201
    user_id = register_response.json()["id"]

    # Verify the account exists in SQLite directly.
    with sqlite3.connect(user_store.DB_PATH) as conn:
        row = conn.execute(
            "SELECT id, email, name FROM users WHERE email = ?",
            (email.lower(),),
        ).fetchone()
    assert row is not None
    assert row[0] == user_id
    assert row[1] == email.lower()
    assert row[2] == name

    # Simulate app restart by reloading the modules and creating a fresh client.
    auth_module = importlib.import_module("app.api.v1.endpoints.auth")
    router_module = importlib.import_module("app.api.v1.router")
    importlib.reload(user_store)
    importlib.reload(auth_module)
    importlib.reload(router_module)
    reloaded_main = importlib.reload(main_module)

    fresh_client = TestClient(reloaded_main.app)
    login_response = fresh_client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    assert "accessToken" in login_response.json()

