"""Error Bank and Vocabulary Bank.

Error Bank: one *pattern* per (category, subtype); each real occurrence is appended with the
learner's own words. The pattern carries an SRS card so recurring errors come back for review.
Vocabulary Bank: one entry per lemma/phrase, tracking exposure, active use and SRS state.
"""
from __future__ import annotations

import uuid
from datetime import date, timedelta

from . import srs, storage
from .privacy import safe

ERROR_CATEGORIES = {"grammar", "vocabulary", "collocation", "register", "pronunciation", "discourse", "fluency"}


def _today() -> date:
    return date.today()


# ---------------- Error Bank ----------------

def load_errors() -> dict:
    return storage.read_json(storage.ERROR_BANK, {"patterns": {}})


def log_error(category: str, subtype: str, original: str, corrected: str, explanation: str = "",
              l1_note: str = "", session_id: str | None = None, source: str = "chat", today: date | None = None) -> dict:
    if category not in ERROR_CATEGORIES:
        raise ValueError(f"category must be one of {sorted(ERROR_CATEGORIES)}")
    if category == "pronunciation" and source == "chat":
        raise ValueError("pronunciation errors require audio evidence (source must not be 'chat')")
    if not original.strip() or not corrected.strip():
        raise ValueError("original and corrected text are required (no fabricated records)")
    today = today or _today()
    bank = load_errors()
    key = f"{category}:{subtype}".lower()
    pat = bank["patterns"].setdefault(key, {
        "category": category, "subtype": subtype, "explanation": explanation, "l1_note": l1_note,
        "occurrences": [], "card": srs.new_card(today),
    })
    if explanation:
        pat["explanation"] = explanation
    if l1_note:
        pat["l1_note"] = l1_note
    pat["occurrences"].append({
        "id": uuid.uuid4().hex[:8], "date": today.isoformat(), "session_id": session_id, "source": source,
        "original": safe(original), "corrected": safe(corrected),
    })
    # A new occurrence of a known pattern means it is not mastered: bring it back soon.
    if len(pat["occurrences"]) > 1:
        pat["card"] = srs.review(pat["card"], 1, today)
    storage.write_json(storage.ERROR_BANK, bank)
    return pat


def recurring_errors(days: int = 14, min_count: int = 2, today: date | None = None) -> list[dict]:
    today = today or _today()
    since = today - timedelta(days=days)
    out = []
    for key, pat in load_errors()["patterns"].items():
        n = sum(1 for o in pat["occurrences"] if date.fromisoformat(o["date"]) >= since)
        if n >= min_count:
            out.append({"key": key, "count": n, "total": len(pat["occurrences"]), **{k: pat[k] for k in ("category", "subtype")}})
    return sorted(out, key=lambda x: -x["count"])


# ---------------- Vocabulary Bank ----------------

def load_vocab() -> dict:
    return storage.read_json(storage.VOCAB_BANK, {"items": {}})


def log_vocab(term: str, context: str = "", used_correctly: bool | None = None, introduced_by: str = "coach",
              definition: str = "", domain: str = "general", session_id: str | None = None, today: date | None = None) -> dict:
    """used_correctly=None means exposure only (coach introduced it); True/False means learner produced it."""
    if not term.strip():
        raise ValueError("term is required")
    today = today or _today()
    bank = load_vocab()
    key = term.strip().lower()
    item = bank["items"].setdefault(key, {
        "term": term.strip(), "definition": definition, "domain": domain, "first_seen": today.isoformat(),
        "exposures": 0, "active_uses": 0, "misuses": 0, "contexts": [], "card": srs.new_card(today),
    })
    if definition:
        item["definition"] = definition
    if used_correctly is None:
        item["exposures"] += 1
    elif used_correctly:
        item["active_uses"] += 1
    else:
        item["misuses"] += 1
        item["card"] = srs.review(item["card"], 1, today)
    if context:
        item["contexts"] = (item["contexts"] + [{"date": today.isoformat(), "text": safe(context), "session_id": session_id}])[-5:]
    storage.write_json(storage.VOCAB_BANK, bank)
    return item


# ---------------- Reviews ----------------

def due_items(today: date | None = None, limit: int = 15) -> list[dict]:
    today = today or _today()
    due = []
    for key, p in load_errors()["patterns"].items():
        if srs.is_due(p["card"], today):
            due.append({"bank": "error", "key": key, "due": p["card"]["due"], "prompt": p["occurrences"][-1]["original"]})
    for key, v in load_vocab()["items"].items():
        if srs.is_due(v["card"], today):
            due.append({"bank": "vocab", "key": key, "due": v["card"]["due"], "prompt": v["term"]})
    return sorted(due, key=lambda d: d["due"])[:limit]


def grade_item(bank: str, key: str, grade: int, today: date | None = None) -> dict:
    today = today or _today()
    if bank == "error":
        data, name, coll = load_errors(), storage.ERROR_BANK, "patterns"
    elif bank == "vocab":
        data, name, coll = load_vocab(), storage.VOCAB_BANK, "items"
    else:
        raise ValueError("bank must be 'error' or 'vocab'")
    if key not in data[coll]:
        raise KeyError(key)
    data[coll][key]["card"] = srs.review(data[coll][key]["card"], grade, today)
    storage.write_json(name, data)
    return data[coll][key]["card"]
