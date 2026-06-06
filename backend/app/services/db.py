"""Database helper that supports SQLite (local dev) or Postgres via
DATABASE_URL (recommended for Supabase). The connect() function returns a
lightweight DB connection wrapper with a uniform API so the rest of the code
doesn't need to change.
"""

from __future__ import annotations

import os
import logging
import importlib
import sqlite3
from pathlib import Path
from threading import Lock
from urllib.parse import parse_qs, unquote, urlsplit

from app.core.config import settings

_USE_POSTGRES = bool(settings.database_url)


if _USE_POSTGRES:
    # Use psycopg2 when DATABASE_URL is provided (Supabase/Postgres)
    psycopg2 = importlib.import_module("psycopg2")
    RealDictCursor = importlib.import_module("psycopg2.extras").RealDictCursor


BASE_DIR = Path(__file__).resolve().parents[2]

# Local SQLite path (fallback). Can be overridden by MYWELL_DB_PATH env var.
if settings.mywell_db_path:
    DB_PATH = Path(settings.mywell_db_path)
else:
    DATA_DIR = BASE_DIR / "data"
    DB_PATH = DATA_DIR / "mywell.db"

_schema_lock = Lock()
_schema_initialized = False


class DBResult:
    def __init__(self, cursor, sqlite_mode: bool):
        self._cursor = cursor
        self._sqlite_mode = sqlite_mode

    def fetchone(self):
        return self._cursor.fetchone()

    def fetchall(self):
        return self._cursor.fetchall()


class DBConnection:
    """Uniform DB connection wrapper.

    Provides: execute(sql, params), executemany, commit, __enter__/__exit__
    and returns DBResult objects with fetchone/fetchall. It also supports
    row access via mapping (dict or sqlite3.Row).
    """

    def __init__(self, conn, sqlite_mode: bool):
        self._conn = conn
        self._sqlite_mode = sqlite_mode

    def _translate_params(self, sql: str) -> str:
        # Convert `?` placeholders to `%s` for psycopg2.
        if self._sqlite_mode:
            return sql
        return sql.replace("?", "%s")

    def execute(self, sql: str, params=()):
        sql_t = self._translate_params(sql)
        cur = self._conn.cursor()
        cur.execute(sql_t, params)
        return DBResult(cur, self._sqlite_mode)

    def executemany(self, sql: str, seq_of_params):
        sql_t = self._translate_params(sql)
        cur = self._conn.cursor()
        cur.executemany(sql_t, seq_of_params)
        return DBResult(cur, self._sqlite_mode)

    def executescript(self, script: str):
        # Only available for SQLite; for Postgres execute the statements one by one.
        if self._sqlite_mode:
            return self._conn.executescript(script)
        cur = self._conn.cursor()
        # Split on semicolons conservatively
        for stmt in [s.strip() for s in script.split(";") if s.strip()]:
            cur.execute(stmt)
        return DBResult(cur, False)

    def commit(self):
        self._conn.commit()

    def close(self):
        try:
            self._conn.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        # commit/close handled by callers as needed
        if exc is None:
            try:
                self.commit()
            except Exception:
                pass
        self.close()


def _postgres_kwargs_from_url(database_url: str) -> dict:
    """Parse a Postgres URL into keyword arguments.

    This is more forgiving than passing the raw URL directly because it allows
    passwords containing special characters like `@` without requiring the user
    to percent-encode them in `.env`.
    """
    parsed = urlsplit(database_url)
    if not parsed.scheme.startswith("postgres"):
        raise ValueError("DATABASE_URL must start with postgres:// or postgresql://")

    # urlsplit() handles most cases, but if the password contains an `@`, the
    # hostname can sometimes be parsed with a leading `@` depending on the raw
    # URL shape. Normalize it defensively.
    host = parsed.hostname or ""
    if host.startswith("@"):
        host = host.lstrip("@").strip()

    kwargs: dict[str, object] = {
        "host": host,
        "port": parsed.port or 5432,
        "dbname": parsed.path.lstrip("/") or "postgres",
        "user": unquote(parsed.username or ""),
        "password": unquote(parsed.password or ""),
        "sslmode": "require",
        "connect_timeout": 10,
    }

    query_params = parse_qs(parsed.query)
    for key, values in query_params.items():
        if values:
            kwargs[key] = values[-1]

    return kwargs


def _connect_sqlite(logger: logging.Logger) -> DBConnection:
    # Ensure data directory exists and use an absolute path for the DB file.
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    db_file = DB_PATH.resolve()
    logger.debug("Connecting to SQLite DB at %s (exists=%s)", db_file, db_file.exists())
    conn = sqlite3.connect(str(db_file))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return DBConnection(conn, sqlite_mode=True)


def get_database_status() -> dict[str, object]:
    """Return a small, safe snapshot of the active database configuration."""
    postgres_kwargs = None
    postgres_host = None
    postgres_port = None
    postgres_dbname = None
    if settings.database_url:
        try:
            postgres_kwargs = _postgres_kwargs_from_url(settings.database_url)
            postgres_host = postgres_kwargs.get("host")
            postgres_port = postgres_kwargs.get("port")
            postgres_dbname = postgres_kwargs.get("dbname")
        except Exception:
            postgres_kwargs = None

    return {
        "app_env": settings.app_env,
        "use_postgres": _USE_POSTGRES,
        "database_url_configured": bool(settings.database_url),
        "database_host": postgres_host,
        "database_port": postgres_port,
        "database_name": postgres_dbname,
        "sqlite_path": str(DB_PATH),
        "sqlite_fallback_enabled": settings.app_env.lower() != "production" and os.getenv("MYWELL_ALLOW_SQLITE_FALLBACK", "1").lower() not in {"0", "false", "no"},
    }


def probe_postgres_connection() -> dict[str, object]:
    """Attempt a direct Postgres connection without SQLite fallback."""
    if not settings.database_url:
        return {"ok": False, "error": "DATABASE_URL is not configured"}

    if not _USE_POSTGRES:
        return {"ok": False, "error": "Postgres mode is disabled"}

    try:
        conn = psycopg2.connect(**_postgres_kwargs_from_url(settings.database_url), cursor_factory=RealDictCursor)
        try:
            cur = conn.cursor()
            cur.execute("SELECT 1 AS ok")
            result = cur.fetchone()
            return {"ok": True, "result": dict(result) if hasattr(result, "keys") else result}
        finally:
            conn.close()
    except Exception as exc:
        return {"ok": False, "error": f"{type(exc).__name__}: {exc}"}


def connect() -> DBConnection:
    """Return a DBConnection wrapper. If DATABASE_URL is set, connect to Postgres
    (Supabase). Otherwise fall back to local SQLite file for dev.
    """
    logger = logging.getLogger("app.services.db")
    if _USE_POSTGRES:
        dsn = settings.database_url
        logger.debug("Connecting to Postgres DB via DATABASE_URL (supabase).")
        try:
            conn = psycopg2.connect(**_postgres_kwargs_from_url(dsn), cursor_factory=RealDictCursor)
            return DBConnection(conn, sqlite_mode=False)
        except Exception as exc:
            allow_fallback = settings.app_env.lower() != "production" and os.getenv("MYWELL_ALLOW_SQLITE_FALLBACK", "1").lower() not in {"0", "false", "no"}
            logger.error("Supabase/Postgres connection failed: %s", exc)
            if allow_fallback:
                logger.warning("Falling back to local SQLite because APP_ENV=%s and SQLite fallback is enabled.", settings.app_env)
                return _connect_sqlite(logger)
            raise

    return _connect_sqlite(logger)


def initialize_schema() -> None:
    """Initialize the DB schema. Works for both SQLite and Postgres. Uses
    the same CREATE TABLE statements; Postgres will accept TEXT/REAL types.
    """
    global _schema_initialized
    if _schema_initialized:
        return

    with _schema_lock:
        if _schema_initialized:
            return

        # Use the wrapper so the same SQL can be executed on either DB.
        with connect() as conn:
            # Use a schema script compatible with both SQLite and Postgres.
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    age INTEGER,
                    gender TEXT
                );
                
                -- Add columns for existing Postgres tables (no effect on SQLite)
                ALTER TABLE IF EXISTS users ADD COLUMN IF NOT EXISTS age INTEGER;
                ALTER TABLE IF EXISTS users ADD COLUMN IF NOT EXISTS gender TEXT;

                CREATE TABLE IF NOT EXISTS mood_entries (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    mood INTEGER NOT NULL,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_mood_entries_user_created
                    ON mood_entries(user_id, created_at DESC);

                CREATE TABLE IF NOT EXISTS stress_assessments (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    max_score INTEGER NOT NULL,
                    percentage REAL NOT NULL,
                    level TEXT NOT NULL,
                    recommendation TEXT NOT NULL,
                    actions_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_stress_assessments_user_created
                    ON stress_assessments(user_id, created_at DESC);

                CREATE TABLE IF NOT EXISTS habit_entries (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    entry_date TEXT NOT NULL,
                    sleep_hours REAL NOT NULL,
                    water_glasses INTEGER NOT NULL,
                    activity_minutes INTEGER NOT NULL,
                    screen_time_minutes INTEGER NOT NULL,
                    UNIQUE(user_id, entry_date),
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_habit_entries_user_date
                    ON habit_entries(user_id, entry_date DESC);

                CREATE TABLE IF NOT EXISTS gamification_state (
                    user_id TEXT PRIMARY KEY,
                    xp INTEGER NOT NULL,
                    streak_days INTEGER NOT NULL,
                    last_active_date TEXT,
                    last_daily_login_award TEXT,
                    unlocked_badge_ids_json TEXT NOT NULL,
                    completed_challenge_dates_json TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS assistant_messages (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    message TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_assistant_messages_user_created
                    ON assistant_messages(user_id, created_at DESC);

                CREATE TABLE IF NOT EXISTS social_posts (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    message TEXT NOT NULL,
                    emoji TEXT,
                    upvotes INTEGER NOT NULL DEFAULT 0,
                    downvotes INTEGER NOT NULL DEFAULT 0,
                    is_safe BOOLEAN NOT NULL DEFAULT TRUE,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_social_posts_upvotes_created
                    ON social_posts(upvotes DESC, created_at DESC);
                """
            )
            conn.commit()

        _schema_initialized = True
