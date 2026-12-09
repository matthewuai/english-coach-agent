# English Communication Agent V1.0: Technical architecture

Status: Phase 1 (architecture and repository setup). Date: 2026-12-09.

## 1. Requirements review

| # | Requirement | Where it lives | Notes / risk |
|---|---|---|---|
| 1 | Personalised coaching | `CLAUDE.md` + `config/learner.json` + `data/learner_profile.json` | |
| 2 | Placement before scores | `coach/placement.py`, `curriculum/placement/protocol.md` | Level is computed, never typed; `assessed_level` stays null until all 4 required sections exist |
| 3 | One question at a time | `CLAUDE.md` §2 rule 1 | Behavioural rule: needs eval tests (Phase 6) |
| 4 | No interruptions | `CLAUDE.md` §2 rule 2, §5 silent logging | Behavioural rule |
| 5 | Structured feedback | `CLAUDE.md` §6 template | |
| 6 | Persistent history | `data/sessions/sessions.jsonl` (append-only) | |
| 7 | Error + vocab tracking | `coach/banks.py` → `error_bank.json`, `vocab_bank.json` | Records require the learner's real words |
| 8 | Spaced repetition | `coach/srs.py` (SM-2) | FSRS upgrade possible later |
| 9 | Adaptive difficulty | `coach/adaptive.py`, `curriculum/difficulty_bands.md` | Needs ≥3 scored sessions before moving |
| 10 | Weekly/monthly reports | `coach/reports.py` → `data/reports/` | Honest "no data" output |
| 11 | Real-life + professional scenarios | `curriculum/scenarios.json` (8 scenarios) | |
| 12 | Audio-gated pronunciation/listening | Guards in `banks.py`, `placement.py`; `docs/VOICE_OPTIONS.md` | Rejects pronunciation records with `source=chat` |
| — | Privacy | `coach/privacy.py`, `docs/PRIVACY.md` | Regex is a safety net only |
| — | No fabrication | Evidence required on every score; reports computed from files | |

## 2. Architecture

```
┌────────────────────────── Conversation layer (LLM) ──────────────────────────┐
│ Claude (Claude Code in this folder) reading CLAUDE.md                         │
│  • persona, one-question rule, delayed correction, feedback template          │
│  • judges rubric scores WITH quoted evidence                                  │
└───────────────┬───────────────────────────────────────────────▲───────────────┘
                │ shell calls: python -m coach …                 │ JSON / Markdown
┌───────────────▼──────────── Deterministic core (Python, stdlib only) ─────────┐
│ sessions.py  placement.py  banks.py  srs.py  adaptive.py  reports.py          │
│ privacy.py (redaction before every write)   storage.py (atomic JSON/JSONL)    │
└───────────────┬───────────────────────────────────────────────────────────────┘
                │
┌───────────────▼──────────── Data (plain files, git-ignored) ──────────────────┐
│ data/learner_profile.json  placement.json  error_bank.json  vocab_bank.json  │
│ data/sessions/sessions.jsonl  data/reports/*.md|json                         │
└───────────────────────────────────────────────────────────────────────────────┘
        ▲                                        ▲
 dashboard/index.html (static, generated)   Phase 5 voice loop (mic → STT + pronunciation
                                            assessment → Claude API → TTS), writes via same CLI
```

**Key design choice: split judgement from bookkeeping.** The LLM is good at conversation and qualitative judgement and bad at remembering, counting and scheduling. Everything that must be exact (history, counts, due dates, band changes, report numbers) is done by deterministic Python, and the LLM reads it back. This is what makes "never fabricate" enforceable rather than a request.

**Why plain files, not a database (V1):** readable by Claude and by the learner, diffable, zero setup, easy to back up in a private git repo. `storage.py` hides this so SQLite can replace it in Phase 3 if volume grows (≈ 90 sessions × a few KB is tiny).

**Why stdlib-only Python:** nothing to install on the learner's machine; runs anywhere Claude Code runs.

## 3. Data model (summary)

- **Profile**: self-reported vs assessed level (never merged), difficulty band + band history with reasons.
- **Session**: id, module, scenario, mode, band, start/end, summary, self-rating, rubric scores (0–5) **each with an evidence quote**, minutes.
- **Error pattern** (`category:subtype`): explanation, L1 note, list of occurrences (date, session, source, original, corrected), SRS card. A repeat occurrence resets the card.
- **Vocab item**: term, definition, domain, exposures vs active uses vs misuses, last 5 contexts, SRS card.
- **Placement**: per-section rubric scores, item counts, evidence, source; derived estimate.

## 4. Technical limitations (identified before implementation)

1. **No native memory between chats.** Claude only "remembers" what is in files it reads. V1 therefore runs in Claude Code inside this folder; the Claude.ai app alone cannot run the `coach` CLI. Mitigation: CLAUDE.md startup protocol always runs `coach status` first.
2. **Claude Code has no voice I/O.** Voice practice needs either the Claude mobile app's voice mode (conversation only, no records, no pronunciation evidence) or a custom voice loop (Phase 5).
3. **Text chat cannot assess pronunciation or listening.** Claude receives text only. Scores for these come only from a speech-assessment API (e.g. Azure Pronunciation Assessment) or real audio playback. Enforced in code.
4. **LLM rubric scoring is subjective and can drift.** Mitigation: fixed rubric anchors, mandatory evidence quotes, calibration samples (Phase 6), re-placement at day 45 and day 90, and band changes only after 3+ sessions.
5. **CEFR estimates are not certification.** Reports must label them "coaching estimate". For an official benchmark, take an external test (e.g. IELTS, Linguaskill) at day 90.
6. **Behavioural rules (one question, no interruptions) are prompt-enforced**, not code-enforced. Phase 6 adds transcript checks.
7. **Delayed correction depends on context.** Errors are held in the conversation until the end; very long sessions risk losing detail. Mitigation: log at the end of each block, keep sessions ≈ 60 min.
8. **Redaction is pattern-based** and cannot recognise every company name. Mitigation: `config/private_terms.txt` blocklist + coach instruction to use placeholders.
9. **The agent cannot start sessions on its own.** Reminders need a scheduler (OS reminder, calendar, or a scheduled task).
10. **Single learner, single device.** Sync across devices = private git repo; no multi-user support in V1.
11. **Timezone** assumed `Asia/Ho_Chi_Minh` in config; change if wrong.

## 5. Runtime options compared

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| **A. Claude Code in a local folder** (CLAUDE.md native) | Zero infra, CLAUDE.md is first-class, can run the CLI, files stay local | Text only, terminal/desktop UI | **V1 runtime** |
| B. Custom web app on Claude API | Own UI, voice possible, mobile | Hosting, auth, API cost, more code | Phase 5 if A proves the method |
| C. Claude.ai Project only | Easiest | No CLI, no reliable persistence, no SRS | Not suitable alone |
