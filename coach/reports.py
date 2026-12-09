"""Weekly / monthly progress reports and static HTML dashboard.

Every figure is computed from data/ files. If there is no data for a metric, the report says so.
"""
from __future__ import annotations

import json
from collections import Counter
from datetime import date, datetime, timedelta
from statistics import mean

from . import banks, sessions, srs, storage
from .placement import load as load_placement


def _in_range(s: dict, start: date, end: date) -> bool:
    d = datetime.fromisoformat(s["started_at"]).date()
    return start <= d <= end


def metrics(start: date, end: date) -> dict:
    hist = [s for s in sessions.history() if _in_range(s, start, end)]
    dims: dict[str, list[float]] = {}
    for s in hist:
        for k, v in (s.get("scores") or {}).items():
            dims.setdefault(k, []).append(v)
    errs = banks.load_errors()["patterns"]
    err_counts = Counter()
    for key, p in errs.items():
        for o in p["occurrences"]:
            if start <= date.fromisoformat(o["date"]) <= end:
                err_counts[key] += 1
    vocab = banks.load_vocab()["items"]
    new_vocab = [v["term"] for v in vocab.values() if start <= date.fromisoformat(v["first_seen"]) <= end]
    return {
        "period": f"{start.isoformat()} to {end.isoformat()}",
        "sessions": len(hist),
        "minutes": sum(s.get("minutes") or 0 for s in hist),
        "modules": dict(Counter(s["module"] for s in hist)),
        "avg_scores": {k: round(mean(v), 2) for k, v in dims.items()},
        "errors_logged": sum(err_counts.values()),
        "top_errors": err_counts.most_common(5),
        "new_vocab": len(new_vocab),
        "vocab_active_total": sum(1 for v in vocab.values() if v["active_uses"] > 0),
        "vocab_mastered": sum(1 for v in vocab.values() if srs.mastered(v["card"])),
        "error_patterns_mastered": sum(1 for p in errs.values() if srs.mastered(p["card"])),
        "profile": sessions.load_profile(),
        "placement_status": load_placement()["status"],
    }


def render_markdown(kind: str, m: dict) -> str:
    p = m["profile"]
    lines = [f"# {kind.title()} progress report", f"_Period: {m['period']}_", ""]
    lines.append(f"- Assessed level: **{p.get('assessed_level') or 'not assessed yet (placement ' + m['placement_status'] + ')'}** · Target: {p['target_level']} · Difficulty band: {p['difficulty_band']}")
    if m["sessions"] == 0:
        lines += ["", "**No sessions recorded in this period.** Nothing else to report."]
        return "\n".join(lines) + "\n"
    lines += [f"- Sessions: {m['sessions']} · Minutes logged: {m['minutes']}",
              f"- Modules: " + ", ".join(f"{k} ({v})" for k, v in m["modules"].items()), "",
              "## Rubric averages (0–5)"]
    lines += [f"- {k}: {v}" for k, v in m["avg_scores"].items()] or ["- No scored sessions."]
    lines += ["", "## Errors", f"- Logged this period: {m['errors_logged']}"]
    lines += [f"- {k}: {n}" for k, n in m["top_errors"]]
    lines += ["", "## Vocabulary", f"- New items: {m['new_vocab']} · Used actively (all time): {m['vocab_active_total']} · Mastered: {m['vocab_mastered']}",
              f"- Error patterns mastered: {m['error_patterns_mastered']}"]
    return "\n".join(lines) + "\n"


def report(kind: str, today: date | None = None) -> str:
    today = today or date.today()
    start = today - timedelta(days=6 if kind == "weekly" else 29)
    md = render_markdown(kind, metrics(start, today))
    storage.write_json(f"reports/{kind}-{today.isoformat()}.json", metrics(start, today))
    path = storage.data_dir() / "reports" / f"{kind}-{today.isoformat()}.md"
    path.write_text(md, encoding="utf-8")
    return md


def dashboard(out_path, today: date | None = None) -> None:
    today = today or date.today()
    hist = sessions.history()
    series = [{"date": s["started_at"][:10], "avg": round(mean(s["scores"].values()), 2)} for s in hist if s.get("scores")]
    m30 = metrics(today - timedelta(days=29), today)
    data = {"generated": today.isoformat(), "series": series, "m30": {k: v for k, v in m30.items() if k != "profile"},
            "profile": m30["profile"], "recurring": banks.recurring_errors(today=today), "due": len(banks.due_items(today, 999))}
    tpl = (storage.ROOT / "dashboard" / "template.html").read_text(encoding="utf-8")
    out_path.write_text(tpl.replace("/*__DATA__*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")), encoding="utf-8")
