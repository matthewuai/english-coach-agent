"""Adaptive learning engine: difficulty band + daily plan.

Difficulty band 1–5 (see curriculum/difficulty_bands.md). Adjusted from the last N completed
sessions using rubric scores and the learner's self-rating. Changes by at most one band per
evaluation, and only after enough evidence (MIN_SESSIONS) to avoid oscillation.
"""
from __future__ import annotations

from datetime import date
from statistics import mean

from . import banks, sessions

WINDOW = 5
MIN_SESSIONS = 3
UP_THRESHOLD = 4.0
DOWN_THRESHOLD = 2.5

# Weekly rotation of the 30-minute main block (Mon=0). Balanced across daily + business focus.
ROTATION = {
    0: "business_english",
    1: "daily_conversation",
    2: "business_english",
    3: "critical_thinking_debate",
    4: "business_english",
    5: "daily_conversation",
    6: "speaking_pronunciation",
}
# Business scenarios cycle in order so all eight get equal coverage over the 90-day cycle.
SCENARIOS = ["international_meetings", "project_management", "software_dev_communication", "vendor_negotiation",
             "ecommerce_shopify", "martech", "ai_automation", "presentations_reporting"]


def evaluate_band(history: list[dict], current: int) -> tuple[int, str]:
    recent = [s for s in history if s.get("module") != "placement"][-WINDOW:]
    if len(recent) < MIN_SESSIONS:
        return current, f"keeping band {current}: only {len(recent)} scored session(s), need {MIN_SESSIONS}"
    scored = [mean(s["scores"].values()) for s in recent if s.get("scores")]
    ratings = [s.get("self_rating") for s in recent[-3:]]
    avg = mean(scored) if scored else None
    if ratings.count("too_hard") >= 2 or (avg is not None and avg < DOWN_THRESHOLD):
        return max(1, current - 1), f"down: avg={avg}, recent ratings={ratings}"
    if avg is not None and avg >= UP_THRESHOLD and "too_hard" not in ratings:
        return min(5, current + 1), f"up: avg={avg:.2f} ≥ {UP_THRESHOLD}"
    if ratings.count("too_easy") >= 2 and (avg is None or avg >= 3.5):
        return min(5, current + 1), f"up: rated too_easy, avg={avg}"
    return current, f"hold: avg={avg}, ratings={ratings}"


def plan(today: date | None = None) -> dict:
    today = today or date.today()
    profile = sessions.load_profile()
    hist = sessions.history()

    from .placement import load as load_placement
    if load_placement()["status"] != "complete":
        return {"date": today.isoformat(), "difficulty_band": profile["difficulty_band"],
                "blocks": [{"minutes": 60, "module": "placement", "note": "Placement must be completed before the adaptive plan starts."}],
                "reason": "placement incomplete"}

    band, reason = evaluate_band(hist, profile["difficulty_band"])
    if band != profile["difficulty_band"]:
        profile.setdefault("band_history", []).append({"date": today.isoformat(), "from": profile["difficulty_band"], "to": band, "reason": reason})
        profile["difficulty_band"] = band
        sessions.save_profile(profile)

    module = ROTATION[today.weekday()]
    scenario = None
    if module in ("business_english", "critical_thinking_debate"):
        done = sum(1 for s in hist if s.get("scenario") in SCENARIOS)
        scenario = SCENARIOS[done % len(SCENARIOS)]

    due = banks.due_items(today)
    recurring = banks.recurring_errors(today=today)
    focus = recurring[0] if recurring else None
    focus_module = "grammar" if focus and focus["category"] == "grammar" else "vocabulary"
    return {
        "date": today.isoformat(),
        "difficulty_band": band,
        "band_reason": reason,
        "blocks": [
            {"minutes": 10, "module": "review", "items": due},
            {"minutes": 30, "module": module, "scenario": scenario},
            {"minutes": 10, "module": focus_module, "focus": focus},
            {"minutes": 10, "module": "feedback"},
        ],
    }
