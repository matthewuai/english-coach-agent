# Placement assessment protocol (about 60–75 minutes, can span 2 sessions)

Rules: one question at a time, no feedback or corrections until the end, no level is mentioned until `coach placement status` reports `complete`.

| # | Section id | Format | Time | How to score |
|---|---|---|---|---|
| 1 | `grammar_vocab` | 30 items, adaptive: start at B2, step up after 3 correct in a row, step down after 2 wrong | 15 min | Record items_total/items_correct + range/accuracy rubric |
| 2 | `reading` | 2 texts (B2 business email, C1 opinion article), 4 questions each incl. inference | 15 min | range/accuracy/coherence from answers |
| 3 | `writing` | 1 task: email to a vendor about a delayed delivery (150–200 words) | 15 min | all 5 dimensions; quote evidence |
| 4 | `speaking_interaction` | 3 parts in chat (or voice): personal intro, professional role-play, opinion debate with follow-ups | 15 min | all 5 dimensions; quote evidence |
| 5 | `listening` *(optional, audio only)* | Coach audio played via TTS, comprehension questions | 10 min | only with `--source tts_audio` |
| 6 | `pronunciation` *(optional, audio only)* | Read-aloud passage scored by assessment API | 5 min | only with `--source azure_pa` (or similar) |

Item banks for sections 1–2 are to be written in Phase 2 (`curriculum/placement/items/`), calibrated against CEFR descriptors.

After completion: present the estimate with per-dimension scores, explain it's a coaching estimate (not an official certificate), and compare it to the self-reported B2+.
