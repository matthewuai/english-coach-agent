"""File-based persistence. JSON for banks/profile, JSONL for append-only session log.

Plain files are deliberate: Claude Code can read them directly, they diff cleanly in git,
and the learner can inspect every record. Swap for SQLite later behind the same API.
"""
from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path
from typing import Any

ROOT = Path(os.environ.get("COACH_HOME", Path(__file__).resolve().parent.parent))
DATA = ROOT / "data"
CONFIG = ROOT / "config"

PROFILE = "learner_profile.json"
ERROR_BANK = "error_bank.json"
VOCAB_BANK = "vocab_bank.json"
SESSIONS = "sessions/sessions.jsonl"
PLACEMENT = "placement.json"
ACTIVE = "sessions/active.json"


def data_dir() -> Path:
    return Path(os.environ.get("COACH_DATA", DATA))


def _path(name: str) -> Path:
    p = data_dir() / name
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def read_json(name: str, default: Any) -> Any:
    p = _path(name)
    if not p.exists():
        return default
    with p.open(encoding="utf-8") as f:
        return json.load(f)


def write_json(name: str, obj: Any) -> None:
    """Atomic write so a crash never leaves a half-written bank."""
    p = _path(name)
    fd, tmp = tempfile.mkstemp(dir=p.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
    os.replace(tmp, p)


def append_jsonl(name: str, obj: dict) -> None:
    with _path(name).open("a", encoding="utf-8") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n")


def read_jsonl(name: str) -> list[dict]:
    p = _path(name)
    if not p.exists():
        return []
    with p.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def delete(name: str) -> None:
    p = _path(name)
    if p.exists():
        p.unlink()


def load_config() -> dict:
    with (CONFIG / "learner.json").open(encoding="utf-8") as f:
        return json.load(f)
