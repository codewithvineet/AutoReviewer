# Memory / Decision Log — AutoReviewer

This file is our running notebook. Update it as we go — it's especially useful context to paste into Antigravity's agent chat when starting a new session, so it doesn't lose track of earlier decisions.

## How to use this file
- Add a new dated entry every time we make a real decision, hit a blocker, or learn something important.
- Keep entries short — a sentence or two each.
- Before starting a new build session, skim this file (and re-paste relevant bits to the AI agent) so context isn't lost between sessions.

---

## Current Status
- **Phase:** 2 complete ✅ — moving into Phase 3 (Diagnosis + Fix Agent)
- **Last updated:** (fill in today's date)

## Decisions Made
- Chosen project: Code Review & Bug-Fix Agent (over inventory agent / browser agent) — strongest pure-SWE signal for resume.
- LLM choice: Groq API (Llama 3.3 70B) as primary, Gemini as backup — both free.
- Agent framework: LangGraph — chosen to clearly show the plan → act → observe → reflect loop.
- Demo repos will be self-created (small Python + pytest projects with seeded bugs) rather than using messy real-world repos, for a clean, reliable demo.
- Retry cap for the verification loop: 3 attempts (documented as a deliberate design decision for interviews).
- IDE: Google Antigravity.
- Package manager: `uv` instead of `pip` (kept `requirements.txt` as a compatibility reference).
- Docker sandbox uses the official `python:3.12-slim` image at runtime (mounted volume) instead of a custom-built Dockerfile — simpler, still fully isolated, easy to justify in an interview.

## Open Questions
- (fill in as they come up — e.g., "Should the reporting agent open a PR or just comment? Decide in Phase 5.")

## Key Learnings / Gotchas
- `git clone` failures return a generic Python traceback unless you check `result.stderr` yourself — always surface the real error message from subprocess calls instead of relying on `check=True`.
- Docker's pip warning about running as root inside a container is expected and harmless for disposable, isolated containers — not a real error.
- Always copy repo URLs directly from GitHub's "Code" button rather than typing them by hand — a single typo'd username caused a `git clone` failure (exit code 128) in Phase 2.

## Session Log
| Date | What we did | What's next |
|---|---|---|
| (today) | Created planning docs (README, PRD, architecture, rules, phases, memory) | Start Phase 0 setup |
| (today) | Completed Phase 0 — all tools installed, seeded-bug demo repo created and verified (5 failed, 3 passed) | Start Phase 1 |
| (today) | Completed Phase 1 — GitHub tool + Analysis Agent working, structured JSON review saved to SQLite | Start Phase 2 |
| (today) | Completed Phase 2 — Docker-based test runner confirmed working, matches direct pytest output (5 failed, 3 passed) | Start Phase 3 |