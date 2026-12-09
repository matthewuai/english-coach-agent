"""Placement assessment: records section results with evidence and derives an *estimated* CEFR level.

The level is computed here from rubric scores; it is never entered by hand. It is an internal
coaching estimate aligned to CEFR descriptors, not an official certification.
"""
from __future__ import annotations

from statistics import mean

from . import storage
from .privacy import safe
from .sessions import load_profile, now, save_profile

REQUIRED = ("grammar_vocab", "reading", "writing", "speaking_interaction")
OPTIONAL = ("listening", "pronunciation")  # audio only
DIMENSIONS = ("range", "accuracy", "fluency", "interaction", "coherence")

# Mean rubric score (0–5) -> CEFR estimate
BANDS = [(1.5, "A2"), (2.5, "B1"), (3.25, "B2"), (3.75, "B2+"), (4.5, "C1"), (5.01, "C2")]


def load() -> dict:
    return storage.read_json(storage.PLACEMENT, {"sections": {}, "status": "not_started"})


def record(section: str, scores: dict, evidence: str, items_total: int | None = None,
           items_correct: int | None = None, source: str = "chat") -> dict:
    if section not in REQUIRED + OPTIONAL:
        raise ValueError(f"section must be one of {REQUIRED + OPTIONAL}")
    if section in OPTIONAL and source == "chat":
        raise ValueError(f"{section} requires real audio evidence")
    if not evidence.strip():
        raise ValueError("evidence is required")
    for k, v in scores.items():
        if k not in DIMENSIONS or not 0 <= float(v) <= 5:
            raise ValueError(f"bad score {k}={v}")
    if items_total is not None and (items_correct is None or not 0 <= items_correct <= items_total):
        raise ValueError("items_correct must be between 0 and items_total")
    p = load()
    p["sections"][section] = {"scores": {k: float(v) for k, v in scores.items()}, "evidence": safe(evidence),
                              "items_total": items_total, "items_correct": items_correct, "source": source,
                              "recorded_at": now()}
    p["status"] = "complete" if all(s in p["sections"] for s in REQUIRED) else "in_progress"
    storage.write_json(storage.PLACEMENT, p)
    if p["status"] == "complete":
        finalize(p)
    return p


def estimate(p: dict) -> dict:
    per_dim: dict[str, list[float]] = {}
    for sec in p["sections"].values():
        for k, v in sec["scores"].items():
            per_dim.setdefault(k, []).append(v)
    dims = {k: round(mean(v), 2) for k, v in per_dim.items()}
    overall = round(mean(dims.values()), 2) if dims else None
    level = next(lbl for cut, lbl in BANDS if overall < cut) if overall is not None else None
    return {"dimensions": dims, "overall": overall, "level": level}


def finalize(p: dict) -> dict:
    est = estimate(p)
    profile = load_profile()
    profile.update({"assessed_level": est["level"], "assessed_at": now(), "placement_dimensions": est["dimensions"],
                    "placement_overall": est["overall"]})
    # Start difficulty band from placement: B1->2, B2->3, B2+->3, C1->4, C2->5
    profile["difficulty_band"] = {"A2": 1, "B1": 2, "B2": 3, "B2+": 3, "C1": 4, "C2": 5}[est["level"]]
    save_profile(profile)
    return est
