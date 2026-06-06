"""Persistent SQLite-backed user store for authentication."""

from __future__ import annotations

import sqlite3
from typing import TypedDict
from uuid import uuid4

from app.core.security import hash_password
from app.services.db import DB_PATH, connect, initialize_schema


class UserRecord(TypedDict):
    id: str
    name: str
    email: str
    password_hash: str
    age: int | None
    gender: str | None


def initialize() -> None:
    initialize_schema()


def _row_to_record(row: sqlite3.Row | None) -> UserRecord | None:
    if row is None:
        return None
    return UserRecord(
        id=row["id"],
        name=row["name"],
        email=row["email"],
        password_hash=row["password_hash"],
        age=row.get("age"),
        gender=row.get("gender"),
    )


def create_user(name: str, email: str, password: str, age: int | None = None, gender: str | None = None) -> UserRecord:
    initialize()
    record = UserRecord(
        id=str(uuid4()),
        name=name,
        email=email.lower(),
        password_hash=hash_password(password),
        age=age,
        gender=gender,
    )
    with connect() as conn:
        conn.execute(
            "INSERT INTO users (id, name, email, password_hash, age, gender) VALUES (?, ?, ?, ?, ?, ?)",
            (record["id"], record["name"], record["email"], record["password_hash"], record["age"], record["gender"]),
        )
        conn.commit()
    return record


def get_user_by_email(email: str) -> UserRecord | None:
    initialize()
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash, age, gender FROM users WHERE email = ?",
            (email.lower(),),
        ).fetchone()
    return _row_to_record(row)


def get_user_by_id(user_id: str) -> UserRecord | None:
    initialize()
    with connect() as conn:
        row = conn.execute(
            "SELECT id, name, email, password_hash, age, gender FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
    return _row_to_record(row)


def update_user(user_id: str, name: str | None = None, age: int | None = None, gender: str | None = None) -> UserRecord | None:
    """Update mutable fields on a user record and return the updated record."""
    initialize()
    fields = []
    params: list = []
    if name is not None:
        fields.append("name = ?")
        params.append(name)
    if age is not None:
        fields.append("age = ?")
        params.append(age)
    if gender is not None:
        fields.append("gender = ?")
        params.append(gender)

    if not fields:
        return get_user_by_id(user_id)

    params.append(user_id)
    sql = f"UPDATE users SET {', '.join(fields)} WHERE id = ?"
    with connect() as conn:
        conn.execute(sql, tuple(params))
        conn.commit()

    return get_user_by_id(user_id)


