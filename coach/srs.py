"""Spaced repetition: SM-2 variant.

Grades 0–5 (SM-2 convention):
  5 perfect recall/production, 4 correct after hesitation, 3 correct with difficulty,
  2 wrong but recognised, 1 wrong, 0 blank.
Items graded < 3 restart at interval 1. Ease never drops below 1.3.
FSRS can replace this later behind the same `review()` signature.
"""
from __future__ import annotations

from datetime import date, timedelta


def new_card(today: date | None = None) -> dict:
    today = today or date.today()
    return {"ease": 2.5, "interval": 0, "reps": 0, "lapses": 0, "due": today.isoformat(), "last_grade": None}


def review(card: dict, grade: int, today: date | None = None) -> dict:
    if not 0 <= grade <= 5:
        raise ValueError("grade must be 0..5")
    today = today or date.today()
    c = dict(card)
    if grade < 3:
        c["reps"] = 0
        c["interval"] = 1
        c["lapses"] = c.get("lapses", 0) + 1
    else:
        c["reps"] = c.get("reps", 0) + 1
        if c["reps"] == 1:
            c["interval"] = 1
        elif c["reps"] == 2:
            c["interval"] = 6
        else:
            c["interval"] = round(c["interval"] * c["ease"])
    c["ease"] = max(1.3, c["ease"] + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02)))
    c["due"] = (today + timedelta(days=c["interval"])).isoformat()
    c["last_grade"] = grade
    c["last_reviewed"] = today.isoformat()
    return c


def is_due(card: dict, today: date | None = None) -> bool:
    today = today or date.today()
    return date.fromisoformat(card["due"]) <= today


def mastered(card: dict) -> bool:
    return card.get("interval", 0) >= 21 and card.get("last_grade", 0) >= 4
