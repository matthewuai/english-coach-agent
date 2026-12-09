# Implementation backlog

Priority: P0 = needed to start coaching, P1 = needed within the first 2 weeks, P2 = later.
Status: ✅ done (Phase 1 skeleton, tested) · ⬜ to do

## Phase 1: Architecture and repository setup
| ID | Item | Pri | Status |
|---|---|---|---|
| P1-01 | Requirements review + architecture + limitations (`docs/ARCHITECTURE.md`) | P0 | ✅ |
| P1-02 | `CLAUDE.md` operating instructions | P0 | ✅ |
| P1-03 | Repo structure, learner config, curriculum skeleton (modules, scenarios, bands, placement protocol) | P0 | ✅ |
| P1-04 | Core package skeleton: storage, sessions, banks, SRS, adaptive, placement, reports, privacy, CLI | P0 | ✅ (8 unit tests pass) |
| P1-05 | Voice options evaluation (`docs/VOICE_OPTIONS.md`) | P1 | ✅ |
| P1-06 | Put the project in a private git repo and on the learner's computer | P0 | ⬜ (needs decision) |

## Phase 2: Core coaching engine and placement assessment
| ID | Item | Pri | Acceptance |
|---|---|---|---|
| P2-01 | Placement item bank: 60 grammar/vocab items B1–C2 tagged by CEFR + skill | P0 | Adaptive selection script; each item has key + distractor rationale |
| P2-02 | Two reading texts per level band with inference questions | P0 | |
| P2-03 | Writing + speaking rubric calibration examples (B2, B2+, C1 samples) | P0 | Coach scores samples within ±0.5 of anchor |
| P2-04 | Run placement with the learner; record results | P0 | `coach placement status` = complete |
| P2-05 | Session scripts per module (opening question bank, follow-up probes per band) | P1 | One-question rule visible in scripts |
| P2-06 | Feedback generator helper: `coach feedback` pulls session errors/vocab into the §6 template | P1 | |

## Phase 3: Persistent memory and learning analytics
| ID | Item | Pri | Acceptance |
|---|---|---|---|
| P3-01 | Session transcript summaries (redacted) linked to session id | P1 | |
| P3-02 | Error taxonomy file with subtypes + Vietnamese L1 notes | P1 | ≥ 30 subtypes |
| P3-03 | Analytics: error rate per 100 words, lexical range (type/token, academic/business word lists), turn length trend | P1 | Computed only from stored text |
| P3-04 | Backup/export command (`coach export`) and schema version field | P2 | |
| P3-05 | Optional SQLite backend behind `storage.py` | P2 | Same tests pass |

## Phase 4: Adaptive learning and spaced repetition
| ID | Item | Pri | Acceptance |
|---|---|---|---|
| P4-01 | Review session flow: `coach due` → coach prompts one item at a time → `coach grade` | P0 | |
| P4-02 | Drill generator from top recurring errors (fill-gap, transformation, error-spotting) | P1 | |
| P4-03 | Tune band thresholds after 2 weeks of real data | P1 | Documented change log |
| P4-04 | Module weighting by weakness (e.g. more grammar if accuracy lags) | P2 | |
| P4-05 | Evaluate FSRS vs SM-2 on real review history | P2 | |
| P4-06 | Re-placement checkpoints at day 45 and day 90 | P1 | |

## Phase 5: User interface and voice integration
| ID | Item | Pri | Acceptance |
|---|---|---|---|
| P5-01 | Dashboard polish: per-skill trend, error heatmap by week, vocab growth | P1 | Data from files only |
| P5-02 | Voice loop prototype: Azure STT + Pronunciation Assessment → Claude API → TTS | P1 | Pronunciation logged with `source=azure_pa` |
| P5-03 | Listening tasks with TTS audio | P2 | |
| P5-04 | Daily reminder (OS/calendar/scheduled task) | P2 | |
| P5-05 | Decide on web/mobile app (runtime option B) | P2 | |

## Phase 6: Testing and continuous improvement
| ID | Item | Pri | Acceptance |
|---|---|---|---|
| P6-01 | Behaviour evals on transcripts: one question per turn, no mid-session corrections | P1 | Automated check script |
| P6-02 | No-fabrication audit: every number in a report traceable to a file | P1 | |
| P6-03 | Privacy tests with realistic business text (VN + EN) | P1 | |
| P6-04 | Monthly retro with learner, adjust CLAUDE.md | P2 | |
