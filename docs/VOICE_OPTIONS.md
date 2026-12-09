# Voice integration options (evaluation, December 2026)

Goal: voice conversation practice, plus pronunciation and listening evaluation **only with real audio evidence**.
Prices change often; check vendor pricing pages before committing.

| Option | What it gives | Pronunciation evidence? | Effort | Notes |
|---|---|---|---|---|
| 1. Claude app voice mode (mobile/desktop) | Spoken conversation with Claude | No: Claude receives a transcript | None | Good for fluency practice. Records must be added afterwards in a Claude Code session by pasting the transcript |
| 2. **Azure AI Speech: Pronunciation Assessment** | STT plus accuracy, fluency, completeness and prosody scores, word/phoneme-level detail for en-US | **Yes** | Medium | Billed as speech-to-text usage. Supports scripted (read-aloud) and unscripted assessment. Best fit for requirement 12 |
| 3. General STT (Whisper, Deepgram, AssemblyAI, etc.) + Claude API + TTS | Low-latency voice loop | No scores; transcript only (word confidence at best) | Medium–High | Use for conversation; combine with option 2 for scoring |
| 4. Speech-to-speech realtime models from other vendors | Very natural latency | No standard pronunciation scores | High | Would move the "brain" away from Claude/CLAUDE.md; not recommended |

## Recommendation
- **Now (Phases 2–4):** text chat in Claude Code; optional voice-mode practice in the Claude app for fluency only.
- **Phase 5:** small Python voice loop: push-to-talk recording → Azure Speech (STT + Pronunciation Assessment in one call) → Claude API with the same CLAUDE.md as system prompt → TTS reply. Pronunciation results are logged via `coach log-error --category pronunciation --source azure_pa` and placement `--source azure_pa`. Listening tasks use TTS audio with `--source tts_audio`.
- Needs: an Azure subscription + Speech resource key, an Anthropic API key. Keys go in environment variables, never in the repo.

Sources: [Azure pronunciation assessment how-to](https://learn.microsoft.com/en-ca/azure/ai-services/speech-service/how-to-pronunciation-assessment), [Azure language learning overview](https://learn.microsoft.com/en-my/Azure/ai-services/speech-service/language-learning-overview), [Azure Speech pricing](https://azure.microsoft.com/en-in/pricing/details/speech), [Pronunciation Assessment pricing Q&A](https://learn.microsoft.com/en-us/answers/questions/5608069/pricing-and-usage-of-pronunciation-assessment-feat), [STT API comparison 2026 (Deepgram)](https://deepgram.com/blog/best-speech-to-text-apis-2026.md).
