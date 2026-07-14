# PRD — AutoReviewer (Autonomous Code Review & Bug-Fix Agent)

## 1. Problem Statement
Manual code review is slow and inconsistent — reviewers often miss bugs that only show up when tests actually run, and fixing a failing test usually requires a human to read the traceback, understand the code, and write a patch. This project builds an agent that automates that entire loop: **review → run tests → diagnose → fix → verify → report** — not just generate suggestions, but actually take action and confirm the action worked.

## 2. Target User
- **Primary (real target):** Recruiters/interviewers evaluating this as a portfolio project — it needs to clearly demonstrate agentic reasoning, tool use, and self-correction.
- **Secondary (simulated real user):** A developer who opens a PR and wants an automated first-pass review + candidate fix before a human reviewer looks at it.

## 3. Goals
- Demonstrate a genuine **agentic loop**: plan → act (use real tools) → observe results → reflect → retry.
- Show integration with **real developer tools**: Git, GitHub, test runners, Docker.
- Produce a **visible reasoning trace** — every decision the agent makes should be inspectable, not a black box.
- Do all of this using **only free-tier tools and APIs** (₹0 spend).

## 4. Non-Goals (explicitly out of scope for MVP)
- Supporting every programming language (MVP = Python repos only, using pytest)
- Supporting massive/enterprise-scale repos (MVP = small demo repos we create ourselves)
- Real production deployment / handling untrusted public PRs at scale
- Building our own LLM or fine-tuning anything

## 5. Core Features (MVP)
| # | Feature | Priority |
|---|---|---|
| 1 | Fetch PR diff + changed files via GitHub API | Must-have |
| 2 | Static review agent (bugs, style, security, missing tests) with structured JSON output | Must-have |
| 3 | Sandbox test execution (Docker + pytest) with structured pass/fail results | Must-have |
| 4 | Diagnosis agent that reasons about failing tests using tracebacks + code context | Must-have |
| 5 | Fix agent that generates a unified diff patch | Must-have |
| 6 | Verification loop — apply patch, re-run tests, retry up to N times if still failing | Must-have |
| 7 | Reporting — post structured comment on GitHub PR or open a new branch/PR with the fix | Must-have |
| 8 | Streamlit dashboard showing live agent reasoning trace | Should-have |
| 9 | Run history stored in SQLite | Should-have |
| 10 | Confidence score / "how sure is the agent" indicator | Nice-to-have |

## 6. Success Metrics (for the portfolio, not a real product)
- Agent successfully fixes at least 4 out of 5 seeded bugs in demo repos, end-to-end, with no human intervention.
- Full reasoning trace is visible and understandable to someone unfamiliar with the code.
- Entire project runs at **zero cost** using free-tier APIs and local Docker.
- Demo can be run live in an interview within 2–3 minutes.

## 7. Constraints
- **Budget:** ₹0. Only free-tier APIs (Groq, Gemini free tier, GitHub API for public repos, Tavily free tier if needed).
- **Compute:** Local machine only (no paid cloud hosting required for MVP).
- **Time:** Should be demoable within ~3-4 weeks of part-time work.
- **Skill level:** Builder is a beginner coder — every step must be explained in detail, no assumed knowledge.

## 8. Assumptions
- Demo/test repositories will be small Python projects we create ourselves with intentionally seeded bugs (since we can't rely on messy real-world repos for a clean demo).
- Groq/Gemini free tier rate limits are sufficient for iterative development and live demos (they are, for this scale).
- Docker Desktop can be installed for free on the builder's machine.

## 9. Risks
| Risk | Mitigation |
|---|---|
| LLM proposes a patch that doesn't actually compile/run | Verification loop catches this — re-run tests, retry up to N times |
| Infinite retry loops burning API quota | Hard cap on retries (e.g., 3 attempts) |
| Free API rate limits hit during demo | Use Groq (very generous free limits) as primary, Gemini as backup |
| Demo repo bugs too easy/too hard to look impressive | Curate 4-5 bugs of increasing difficulty in Phase 0 |
