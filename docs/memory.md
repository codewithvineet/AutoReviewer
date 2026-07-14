# Memory / Decision Log — AutoReviewer

This file is our running notebook. Update it as we go — it's especially useful context to paste into Antigravity's agent chat when starting a new session, so it doesn't lose track of earlier decisions.

## How to use this file
- Add a new dated entry every time we make a real decision, hit a blocker, or learn something important.
- Keep entries short — a sentence or two each.
- Before starting a new build session, skim this file (and re-paste relevant bits to the AI agent) so context isn't lost between sessions.

---

## Current Status
- **Phase:** 0 — Setup & Foundations
- **Last updated:** (fill in date)

## Decisions Made
- Chosen project: Code Review & Bug-Fix Agent (over inventory agent / browser agent) — strongest pure-SWE signal for resume.
- LLM choice: Groq API (Llama 3.3 70B) as primary, Gemini as backup — both free.
- Agent framework: LangGraph — chosen to clearly show the plan → act → observe → reflect loop.
- Demo repos will be self-created (small Python + pytest projects with seeded bugs) rather than using messy real-world repos, for a clean, reliable demo.
- Retry cap for the verification loop: 3 attempts (documented as a deliberate design decision for interviews).
- IDE: Google Antigravity.

## Open Questions
- (fill in as they come up — e.g., "Should the reporting agent open a PR or just comment? Decide in Phase 5.")

## Key Learnings / Gotchas
- (fill in as we hit real issues during setup/build — e.g., API quirks, Docker issues on your OS, etc.)

## Session Log
| Date | What we did | What's next |
|---|---|---|
| (today) | Created planning docs (README, PRD, architecture, rules, phases, memory) | Start Phase 0 setup |
