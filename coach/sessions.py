"""Session lifecycle and learner profile."""
from __future__ import annotations

import uuid
from datetime import datetime, timezone

from . import storage
from .privacy import safe

MODULES = {"daily_conversation", "business_english", "speaking_pronunciation", "critical_thinking_debate",
           "vocabulary", "grammar", "placement", "progress"}
DIMENSIONS = ("range", "accuracy", "fluency", "interaction", "coherence")
RATINGS = {"too_easy", "right", "too_hard"}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_profile() -> dict:
    cfg = storage.load_config()
    return storage.read_json(storage.PROFILE, {
        "learner_id": cfg["learner_id"], "self_reported_level": cfg["self_reported_level"],
        "target_level": cfg["target_level"], "assessed_level": None, "assessed_at": None,
        "difficulty_band": 3, "created_at": now(),
    })


def save_profile(p: dict) -> None:
    storage.write_json(storage.PROFILE, p)


def start(module: str, mode: str = "chat", scenario: str | None = None) -> dict:
    if module not in MODULES:
        raise ValueError(f"module must be one of {sorted(MODULES)}")
    if mode not in {"chat", "voice"}:
        raise ValueError("mode must be chat or voice")
    if storage.read_json(storage.ACTIVE, None):
        raise RuntimeError("a session is already active; end it first")
    profile = load_profile()
    s = {"id": uuid.uuid4().hex[:10], "started_at": now(), "module": module, "scenario": scenario, "mode": mode,
         "difficulty_band": profile["difficulty_band"]}
    storage.write_json(storage.ACTIVE, s)
    save_profile(profile)
    return s


def active() -> dict | None:
    return storage.read_json(storage.ACTIVE, None)


def end(summary: str, rating: str | None = None, scores: dict | None = None, evidence: dict | None = None,
        minutes: int | None = None) -> dict:
    """scores: {dimension: 0..5}. Every score needs an evidence quote (no fabricated scores)."""
    s = active()
    if not s:
        raise RuntimeError("no active session")
    scores = scores or {}
    evidence = evidence or {}
    for dim, val in scores.items():
        if dim not in DIMENSIONS:
            raise ValueError(f"unknown dimension {dim}")
        if not 0 <= float(val) <= 5:
            raise ValueError("scores are 0..5")
        if not evidence.get(dim, "").strip():
            raise ValueError(f"score for '{dim}' needs an evidence quote")
    if rating is not None and rating not in RATINGS:
        raise ValueError(f"rating must be one of {sorted(RATINGS)}")
    s.update({
        "ended_at": now(), "summary": safe(summary), "self_rating": rating,
        "scores": {k: float(v) for k, v in scores.items()},
        "evidence": {k: safe(v) for k, v in evidence.items()},
        "minutes": minutes,
    })
    storage.append_jsonl(storage.SESSIONS, s)
    storage.delete(storage.ACTIVE)
    return s


def history() -> list[dict]:
    return storage.read_jsonl(storage.SESSIONS)
