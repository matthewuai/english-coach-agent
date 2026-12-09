# Privacy and data protection

- All learner data stays in `data/` on the learner's own machine. `data/` and `config/private_terms.txt` are git-ignored.
- Every text written to `data/` passes through `coach/privacy.py`: emails, URLs, phone numbers, API keys/tokens, money amounts and long numeric IDs are replaced with placeholders.
- Add company names, client names and product codenames, one per line, to `config/private_terms.txt`; they are replaced with `[REDACTED]`.
- The coach uses real details in conversation only and writes placeholders (`[CLIENT]`, `[AMOUNT]`) in records.
- Never store passwords or keys in prompts, config or data. Voice API keys go in environment variables.
- Regex redaction is a safety net and can miss things. Review `data/` before sharing it with anyone.
- Delete everything: remove the `data/` folder.
