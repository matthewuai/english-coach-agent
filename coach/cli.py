"""`python -m coach <command>`: the deterministic record-keeping layer Claude calls during sessions."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import adaptive, banks, placement, reports, sessions, storage
from .privacy import safe


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=2) if not isinstance(obj, str) else obj)


def _kv(pairs: list[str] | None) -> dict:
    out = {}
    for p in pairs or []:
        k, _, v = p.partition("=")
        out[k.strip()] = v
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="coach")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("status")
    sub.add_parser("plan")

    ss = sub.add_parser("session")
    ssub = ss.add_subparsers(dest="action", required=True)
    st = ssub.add_parser("start")
    st.add_argument("--module", required=True)
    st.add_argument("--mode", default="chat")
    st.add_argument("--scenario")
    en = ssub.add_parser("end")
    en.add_argument("--summary", required=True)
    en.add_argument("--rating", choices=sorted(sessions.RATINGS))
    en.add_argument("--minutes", type=int)
    en.add_argument("--score", action="append", help="dimension=0..5 (repeatable)")
    en.add_argument("--evidence", action="append", help="dimension=quote (repeatable, required per score)")

    le = sub.add_parser("log-error")
    le.add_argument("--category", required=True)
    le.add_argument("--subtype", required=True)
    le.add_argument("--original", required=True)
    le.add_argument("--corrected", required=True)
    le.add_argument("--explanation", default="")
    le.add_argument("--l1-note", default="")
    le.add_argument("--source", default="chat")

    lv = sub.add_parser("log-vocab")
    lv.add_argument("--term", required=True)
    lv.add_argument("--context", default="")
    lv.add_argument("--definition", default="")
    lv.add_argument("--domain", default="general")
    lv.add_argument("--used-correctly", choices=["true", "false"], help="omit for exposure only")

    sub.add_parser("due")
    gr = sub.add_parser("grade")
    gr.add_argument("--bank", required=True, choices=["error", "vocab"])
    gr.add_argument("--key", required=True)
    gr.add_argument("--grade", required=True, type=int)

    pl = sub.add_parser("placement")
    psub = pl.add_subparsers(dest="action", required=True)
    psub.add_parser("status")
    pr = psub.add_parser("record")
    pr.add_argument("--section", required=True)
    pr.add_argument("--score", action="append", required=True, help="dimension=0..5")
    pr.add_argument("--evidence", required=True)
    pr.add_argument("--items-total", type=int)
    pr.add_argument("--items-correct", type=int)
    pr.add_argument("--source", default="chat")

    rp = sub.add_parser("report")
    rp.add_argument("kind", choices=["weekly", "monthly"])
    sub.add_parser("dashboard")
    rd = sub.add_parser("redact")
    rd.add_argument("text")

    a = ap.parse_args(argv)
    try:
        if a.cmd == "status":
            _print({"profile": sessions.load_profile(), "placement": placement.load()["status"],
                    "active_session": sessions.active(), "due_reviews": len(banks.due_items(limit=999)),
                    "recurring_errors": banks.recurring_errors()[:5], "sessions_total": len(sessions.history())})
        elif a.cmd == "plan":
            _print(adaptive.plan())
        elif a.cmd == "session" and a.action == "start":
            _print(sessions.start(a.module, a.mode, a.scenario))
        elif a.cmd == "session" and a.action == "end":
            _print(sessions.end(a.summary, a.rating, _kv(a.score), _kv(a.evidence), a.minutes))
        elif a.cmd == "log-error":
            s = sessions.active()
            _print(banks.log_error(a.category, a.subtype, a.original, a.corrected, a.explanation, a.l1_note,
                                   s["id"] if s else None, a.source))
        elif a.cmd == "log-vocab":
            s = sessions.active()
            used = None if a.used_correctly is None else a.used_correctly == "true"
            _print(banks.log_vocab(a.term, a.context, used, definition=a.definition, domain=a.domain,
                                   session_id=s["id"] if s else None))
        elif a.cmd == "due":
            _print(banks.due_items())
        elif a.cmd == "grade":
            _print(banks.grade_item(a.bank, a.key, a.grade))
        elif a.cmd == "placement" and a.action == "status":
            p = placement.load()
            _print({**p, "estimate": placement.estimate(p) if p["status"] == "complete" else None,
                    "missing": [s for s in placement.REQUIRED if s not in p["sections"]]})
        elif a.cmd == "placement" and a.action == "record":
            _print(placement.record(a.section, _kv(a.score), a.evidence, a.items_total, a.items_correct, a.source))
        elif a.cmd == "report":
            _print(reports.report(a.kind))
        elif a.cmd == "dashboard":
            out = storage.ROOT / "dashboard" / "index.html"
            reports.dashboard(out)
            _print(f"wrote {out}")
        elif a.cmd == "redact":
            _print(safe(a.text))
    except (ValueError, KeyError, RuntimeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
