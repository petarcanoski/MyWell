"""Assistant service for MyWell's Phase 7 AI wellness assistant.

The assistant is intentionally scoped to the user's own wellbeing context:
Mood Tracker, Stress Assessment, Healthy Habits, and previously stored assistant
messages. It should decline unrelated general-knowledge questions.
"""

from __future__ import annotations

import httpx
import re
from datetime import UTC, datetime
from uuid import uuid4

from app.services.db import connect, initialize_schema
from app.services import mood_service, stress_service, habits_service
from app.core.config import settings

_WELLNESS_KEYWORDS = (
    "mood",
    "stress",
    "stressed",
    "anxious",
    "anxiety",
    "sad",
    "down",
    "tired",
    "sleep",
    "habits",
    "habit",
    "water",
    "exercise",
    "screen time",
    "wellbeing",
    "wellness",
    "school",
    "exam",
    "exams",
    "focus",
    "routine",
    "coping",
    "feel",
    "feeling",
    "help",
    "advice",
    "support",
)

_TOKEN_RE = re.compile(r"[a-z0-9']+")


def _row_to_message(row):
    return {
        "id": row["id"],
        "user_id": row["user_id"],
        "role": row["role"],
        "message": row["message"],
        "created_at": datetime.fromisoformat(row["created_at"]),
    }


def _tokenize(text: str) -> set[str]:
    return {token for token in _TOKEN_RE.findall(text.lower()) if len(token) > 2}


def _intent_matches_domain(user_message: str, domain: str) -> bool:
    text = user_message.lower()
    if domain == "mood":
        return any(word in text for word in ("mood", "feel", "feeling", "sad", "down", "happy"))
    if domain == "stress":
        return any(word in text for word in ("stress", "stressed", "anxious", "anxiety", "overwhelmed", "exam"))
    if domain == "habits":
        return any(word in text for word in ("sleep", "water", "exercise", "screen time", "routine", "habit"))
    return False


def _recency_bonus(created_at: datetime) -> float:
    age_days = max((datetime.now(UTC) - created_at).total_seconds() / 86400.0, 0.0)
    if age_days <= 1:
        return 3.0
    if age_days <= 7:
        return 2.0
    if age_days <= 30:
        return 1.0
    return 0.0


def _score_candidate(user_tokens: set[str], user_message: str, candidate: dict) -> float:
    candidate_tokens = _tokenize(candidate["text"])
    overlap = len(user_tokens & candidate_tokens)
    score = overlap * 3.0 + _recency_bonus(candidate["created_at"])
    if _intent_matches_domain(user_message, candidate["domain"]):
        score += 2.5
    return score


def _candidate_payload(domain: str, text: str, created_at: datetime, evidence: str) -> dict:
    domain_to_link = {
        "mood": "/mood",
        "stress": "/stress",
        "habits": "/habits",
    }
    return {
        "domain": domain,
        "text": text,
        "created_at": created_at,
        "evidence": evidence,
        "link": domain_to_link.get(domain),
    }


def _collect_mood_candidates(user_id: str) -> list[dict]:
    candidates: list[dict] = []
    try:
        entries = mood_service.get_user_mood_history(user_id, days=30)
    except Exception:
        return candidates

    for entry in entries:
        text_parts = [f"Mood score {entry.mood}/10"]
        if entry.notes:
            text_parts.append(f"Notes: {entry.notes}")
        text = " | ".join(text_parts)
        evidence = f"Mood on {entry.created_at.date().isoformat()}: {entry.mood}/10" + (f" — {entry.notes}" if entry.notes else "")
        candidates.append(_candidate_payload("mood", text, entry.created_at, evidence))
    return candidates


def _collect_stress_candidates(user_id: str) -> list[dict]:
    candidates: list[dict] = []
    try:
        history = stress_service.get_assessment_history(user_id, limit=10)
    except Exception:
        return candidates

    for entry in history.entries:
        text = (
            f"Stress level {entry.level}; score {entry.score}/{entry.max_score}; "
            f"recommendation {entry.recommendation}; actions {'; '.join(entry.actions)}"
        )
        evidence = f"Stress on {entry.created_at.date().isoformat()}: level {entry.level}, {entry.percentage}%"
        candidates.append(_candidate_payload("stress", text, entry.created_at, evidence))
    return candidates


def _collect_habit_candidates(user_id: str) -> list[dict]:
    candidates: list[dict] = []
    try:
        history = habits_service.get_history(user_id, days=30)
    except Exception:
        return candidates

    for entry in history.entries:
        text = (
            f"Habits on {entry.date.isoformat()}: sleep {entry.sleep_hours} hours, water {entry.water_glasses} glasses, "
            f"activity {entry.activity_minutes} minutes, screen time {entry.screen_time_minutes} minutes"
        )
        evidence = (
            f"Habits on {entry.date.isoformat()}: sleep {entry.sleep_hours}h, water {entry.water_glasses}, "
            f"activity {entry.activity_minutes}m, screen {entry.screen_time_minutes}m"
        )
        created_at = datetime.combine(entry.date, datetime.min.time(), tzinfo=UTC)
        candidates.append(_candidate_payload("habits", text, created_at, evidence))
    return candidates


def _retrieve_context_candidates(user_id: str, user_message: str, limit: int = 4) -> list[dict]:
    candidates = [
        *_collect_mood_candidates(user_id),
        *_collect_stress_candidates(user_id),
        *_collect_habit_candidates(user_id),
    ]
    if not candidates:
        return []

    user_tokens = _tokenize(user_message)
    ranked = sorted(
        candidates,
        key=lambda candidate: (_score_candidate(user_tokens, user_message, candidate), candidate["created_at"]),
        reverse=True,
    )

    selected = [candidate for candidate in ranked if _score_candidate(user_tokens, user_message, candidate) > 0][:limit]
    if selected:
        return selected

    # Fallback to the most recent evidence when there is no keyword overlap.
    return ranked[:limit]


def save_message(user_id: str, role: str, message: str):
    initialize_schema()
    mid = str(uuid4())
    created_at = datetime.now(UTC)
    with connect() as conn:
        conn.execute(
            "INSERT INTO assistant_messages (id, user_id, role, message, created_at) VALUES (?, ?, ?, ?, ?)",
            (mid, user_id, role, message, created_at.isoformat()),
        )
        conn.commit()

    return {"id": mid, "user_id": user_id, "role": role, "message": message, "created_at": created_at}


def get_history(user_id: str, limit: int = 100):
    initialize_schema()
    with connect() as conn:
        rows = conn.execute(
            "SELECT id, user_id, role, message, created_at FROM assistant_messages WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()

    # return in chronological order (oldest first)
    return [ _row_to_message(row) for row in reversed(rows) ]


def _is_wellness_question(user_message: str) -> bool:
    text = user_message.lower()
    return any(keyword in text for keyword in _WELLNESS_KEYWORDS)


def _format_mood_context(user_id: str) -> list[str]:
    mood_stats = mood_service.get_mood_statistics(user_id)
    lines = [
        f"Mood entries in last 30 days: {mood_stats.get('total_entries', 0)}",
        f"Average mood: {mood_stats.get('average_mood', 0.0)} / 10",
    ]
    today = mood_stats.get("today_mood")
    if today:
        lines.append(f"Today mood: {today.mood}/10")
        if today.notes:
            lines.append(f"Today mood note: {today.notes}")
    last_7 = mood_stats.get("last_7_day_average")
    if last_7 is not None:
        lines.append(f"Last 7 day average mood: {last_7}")
    return lines


def _format_stress_context(user_id: str) -> list[str]:
    assessment = stress_service.get_latest_assessment(user_id)
    if not assessment:
        return ["No stress assessment has been completed yet."]

    lines = [
        f"Latest stress level: {assessment.level}",
        f"Stress percentage: {assessment.percentage}%",
        f"Recommendation: {assessment.recommendation}",
    ]
    if assessment.actions:
        lines.append("Suggested actions: " + "; ".join(assessment.actions))
    return lines


def _format_habits_context(user_id: str) -> list[str]:
    if not hasattr(habits_service, "get_stats"):
        return ["Healthy Habits data is unavailable."]

    try:
        habits = habits_service.get_stats(user_id)
    except Exception:
        return ["Healthy Habits data could not be loaded."]

    lines = [
        f"Habit entries recorded: {habits.total_entries}",
        f"Current streak days: {habits.current_streak_days}",
        f"Longest streak days: {habits.longest_streak_days}",
    ]
    latest = habits.latest_entry
    if latest:
        lines.extend(
            [
                f"Latest sleep hours: {latest.sleep_hours}",
                f"Latest water glasses: {latest.water_glasses}",
                f"Latest activity minutes: {latest.activity_minutes}",
                f"Latest screen time minutes: {latest.screen_time_minutes}",
            ]
        )
    return lines


def _build_context(user_id: str) -> str:
    parts = [
        "MyWell context is limited to this user's wellbeing data.",
        "Use only the facts below and do not invent information.",
        "",
        "[Mood Tracker]",
        *[f"- {line}" for line in _format_mood_context(user_id)],
        "",
        "[Stress Assessment]",
        *[f"- {line}" for line in _format_stress_context(user_id)],
        "",
        "[Healthy Habits]",
        *[f"- {line}" for line in _format_habits_context(user_id)],
    ]
    return "\n".join(parts)


def _build_rag_context(user_id: str, user_message: str) -> tuple[str, list[str]]:
    selected = _retrieve_context_candidates(user_id, user_message)
    if not selected:
        return _build_context(user_id), []

    evidence_lines = [
        {
            "text": f"[{candidate['domain'].title()}] {candidate['evidence']}",
            "link": candidate.get("link"),
        }
        for candidate in selected
    ]
    context_lines = [
        "MyWell context is limited to this user's wellbeing data.",
        "Use only the evidence below and do not invent information.",
        "",
        "[Retrieved Evidence]",
        *[f"- {line['text']}" for line in evidence_lines],
    ]
    return "\n".join(context_lines), evidence_lines


def _call_gemini_chat(system_prompt: str, user_message: str) -> str:
    # Call Google Generative API (Gemini) via REST if configured. The project
    # supports providing GEMINI_API_KEY and GEMINI_MODEL in env/.env.
    api_key = settings.gemini_api_key
    model = settings.gemini_model
    if not api_key:
        raise RuntimeError("GEMINI API key not configured")

    # Gemini REST endpoint.
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    params = {"key": api_key}
    payload = {
        "systemInstruction": {
            "parts": [
                {
                    "text": system_prompt,
                }
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {
                        "text": user_message,
                    }
                ],
            }
        ],
        "generationConfig": {
            "maxOutputTokens": 400,
            "temperature": 0.7,
        },
    }

    resp = httpx.post(url, params=params, json=payload, timeout=30.0)
    resp.raise_for_status()
    data = resp.json()

    # Response typically contains candidates with content/parts fields.
    candidates = data.get("candidates") or []
    if candidates:
        first = candidates[0]
        content = first.get("content") or {}
        parts = content.get("parts") or []
        if parts:
            first_part = parts[0]
            if isinstance(first_part, dict):
                return first_part.get("text", "")
        return first.get("output") or first.get("text") or ""

    # Some versions use 'candidates' -> [{'content': '...'}] or 'output' directly.
    return data.get("output", "") or data.get("text", "") or ""


def _no_context_reply() -> str:
    return (
        "Sorry, I don't have context for that. I can only help with your MyWell data from Mood Tracker, "
        "Stress Assessment, and Healthy Habits. Try asking about how you're feeling, stress, sleep, water, "
        "exercise, screen time, or what your recent wellbeing patterns suggest."
    )


def generate_response(user_id: str, user_message: str) -> dict:
    # Persist user message
    save_message(user_id, "user", user_message)

    # Strict scope guard: decline general-knowledge or unrelated requests.
    if not _is_wellness_question(user_message):
        reply_text = _no_context_reply()
        return save_message(user_id, "assistant", reply_text)

    # Build context
    context, evidence_lines = _build_rag_context(user_id, user_message)
    system_prompt = (
        "You are MyWell, a friendly adolescent wellbeing assistant. You MUST answer only from the context provided. "
        "The context is limited to the current user's Mood Tracker, Stress Assessment, and Healthy Habits data. "
        "If the user asks about anything outside that context, reply exactly that you do not have context for it and invite them to ask about their wellbeing data. "
        "Never answer general knowledge, world facts, biographies, news, or anything not grounded in the provided context. "
        "Be brief, concrete, and empathetic.\n\n" + context
    )

    # Generate reply using Gemini if configured, otherwise fallback to heuristic
    if settings.gemini_api_key:
        try:
            reply_text = _call_gemini_chat(system_prompt, user_message)
        except Exception as exc:
            reply_text = f"Sorry, I couldn't reach Gemini right now. Try asking about your mood, stress, or habits, and I can still help based on that context. ({exc})"
    else:
        reply_text = _no_context_reply()

    # Save assistant reply
    resp = save_message(user_id, "assistant", reply_text)
    resp["evidence"] = evidence_lines
    return resp

