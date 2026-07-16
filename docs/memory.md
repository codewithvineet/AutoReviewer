# Memory / Decision Log — AutoReviewer

This file is our running notebook. Update it as we go — it's especially useful context to paste into Antigravity's agent chat when starting a new session, so it doesn't lose track of earlier decisions.

## How to use this file
- Add a new dated entry every time we make a real decision, hit a blocker, or learn something important.
- Keep entries short — a sentence or two each.
- Before starting a new build session, skim this file (and re-paste relevant bits to the AI agent) so context isn't lost between sessions.

---

## Current Status
- **Phase:** 6 complete ✅ — moving into Phase 7 (Polish, Docs & Resume Packaging)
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
- Fix Agent returns full corrected files (not diffs) — more reliable than patch/diff formats for files this size.
- Fix Agent uses a plain-text delimiter format (`<<<FILE: ...>>> ... <<<END FILE>>>`) instead of JSON mode — see Key Learnings below for why.
- Reporting is a deterministic template (`report_formatter.py`), not an LLM call — avoids the risk of an LLM subtly misreporting real facts (test results, files changed).
- GitHub PAT must be a **classic** token with `repo` scope — fine-grained tokens need Contents + Issues + Pull requests permissions all individually set to "Read and write," which is easy to miss and caused a 403 error when posting PR comments.

## Open Questions
- (fill in as they come up — e.g., "Should the reporting agent open a PR or just comment? Decide in Phase 5.")

## Key Learnings / Gotchas
- `git clone` failures return a generic Python traceback unless you check `result.stderr` yourself — always surface the real error message from subprocess calls instead of relying on `check=True`.
- Docker's pip warning about running as root inside a container is expected and harmless for disposable, isolated containers — not a real error.
- Always copy repo URLs directly from GitHub's "Code" button rather than typing them by hand — a single typo'd username caused a `git clone` failure (exit code 128) in Phase 2.
- **Big one (Phase 3):** asking an LLM to return a full source code file as an escaped JSON string (via `response_format={"type": "json_object"}`) is fragile. Files with triple-quoted docstrings and lots of newlines caused the model to produce malformed JSON — the string field came back empty/garbled instead of raising a clean error. Fixed by switching the Fix Agent to a plain-text delimiter format (`<<<FILE: path>>> ... <<<END FILE>>>`) instead of JSON mode, which sidesteps escaping entirely. Lesson: use JSON mode for small structured data (like the Diagnosis Agent's output), but use plain delimited text for large code/text blobs.
- Always add an explicit `max_tokens` value on LLM calls that generate long content — an unset/low default can silently truncate output.
- Add safety checks that raise loud, clear errors on suspiciously short/empty generated content, rather than silently writing a broken file to disk and failing mysteriously two steps later.
- GitHub's "Resource not accessible by personal access token" 403 error on PR comments almost always means a fine-grained token is missing the "Issues" write permission (PR comments use the Issues API under the hood) — switching to a classic token with the `repo` scope fixed it instantly.

## Session Log
| Date | What we did | What's next |
|---|---|---|
| (today) | Created planning docs (README, PRD, architecture, rules, phases, memory) | Start Phase 0 setup |
| (today) | Completed Phase 0 — all tools installed, seeded-bug demo repo created and verified (5 failed, 3 passed) | Start Phase 1 |
| (today) | Completed Phase 1 — GitHub tool + Analysis Agent working, structured JSON review saved to SQLite | Start Phase 2 |
| (today) | Completed Phase 2 — Docker-based test runner confirmed working, matches direct pytest output (5 failed, 3 passed) | Start Phase 3 |
| (today) | Completed Phase 3 — Diagnosis + Fix Agent working end-to-end after fixing a JSON-escaping bug in the Fix Agent (switched to delimiter-based text format); full run now produces 8/8 passing tests | Start Phase 4 (retry loop) |
| (today) | Completed Phase 4 — verification loop tested with simulated incomplete-fix scenario (correctly retried and succeeded on attempt 2) and simulated stuck scenario (correctly stopped at 3 attempts, reported "unresolved"); real run on demo repo fixed all bugs in 1 attempt | Start Phase 5 (Reporting) |
| (today) | Completed Phase 5 — hit and fixed a fine-grained-token permission error (403), then confirmed: posted a real comment on PR #1, and opened a real fix PR (#2) with the corrected code via GitHub API | Start Phase 6 (Dashboard) |
| (today) | Completed Phase 6 — Streamlit dashboard built, tested (headless boot check + import checks), and confirmed working live by the user | Start Phase 7 (Polish & resume packaging) |