"""Redaction of personal and company-sensitive data before anything is persisted.

Regex redaction is a safety net, not a guarantee. CLAUDE.md also instructs the coach to
replace client names, amounts and internal details with placeholders before logging.
"""
from __future__ import annotations

import re

_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("[EMAIL]", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("[URL]", re.compile(r"https?://\S+")),
    ("[SECRET]", re.compile(r"\b(?:sk|pk|shpat|shpss|ghp|xox[bp])[-_][A-Za-z0-9_-]{8,}\b")),
    ("[PHONE]", re.compile(r"(?<!\w)\+?\d[\d\s().-]{8,}\d(?!\w)")),
    ("[AMOUNT]", re.compile(r"(?:[$€£₫]|USD|VND|EUR)\s?\d[\d,.]*(?:\s?(?:k|m|bn|million|billion))?", re.I)),
    ("[AMOUNT]", re.compile(r"\b\d[\d,.]*\s?(?:USD|VND|EUR|dollars|đồng|dong)\b", re.I)),
    ("[ID]", re.compile(r"\b\d{9,}\b")),
]


def redact(text: str, extra_terms: list[str] | None = None) -> str:
    if not text:
        return text
    out = text
    for placeholder, pat in _PATTERNS:
        out = pat.sub(placeholder, out)
    for term in extra_terms or []:
        if term.strip():
            out = re.sub(re.escape(term), "[REDACTED]", out, flags=re.I)
    return out


def load_blocklist() -> list[str]:
    """Optional user-maintained list of company/client names (config/private_terms.txt, git-ignored)."""
    from .storage import CONFIG

    p = CONFIG / "private_terms.txt"
    if not p.exists():
        return []
    return [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]


def safe(text: str) -> str:
    return redact(text, load_blocklist())
