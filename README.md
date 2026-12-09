# English Communication Agent V1.0

Persistent, adaptive English coach (B2+ → C1, Daily + Business English, Vietnamese L1) that runs in **Claude Code** using `CLAUDE.md` as its operating instructions, with a small Python core for exact record-keeping.

## Quick start
```bash
cd english-agent
claude                     # open Claude Code here; it reads CLAUDE.md
# inside, say: "Start today's session"
```
The coach runs `python -m coach status` and `python -m coach plan`. The first sessions are the placement assessment.

## Layout
```
CLAUDE.md                 operating instructions (primary)
config/learner.json       learner configuration
curriculum/               modules, 8 business scenarios, difficulty bands, placement protocol
coach/                    Python core (stdlib only): storage, sessions, placement, banks, srs, adaptive, reports, privacy, cli
dashboard/template.html   static progress dashboard (python -m coach dashboard → dashboard/index.html)
data/                     learner records (git-ignored, created on first use)
docs/                     ARCHITECTURE, BACKLOG, VOICE_OPTIONS, PRIVACY
tests/                    python -m unittest discover -s tests
```

## CLI
`status` · `plan` · `session start|end` · `log-error` · `log-vocab` · `due` · `grade` · `placement status|record` · `report weekly|monthly` · `dashboard` · `redact`

Requires Python 3.10+. No packages to install.
