# Rules — AutoReviewer

These rules apply to both the human builder (you) and any AI agent (Antigravity's agent, Claude, etc.) helping build this project. Keep this file at the project root — Antigravity's agent will read it as persistent context if you also copy the key points into its rules panel (see Phase 0 setup steps).

## 1. Cost Rules — non-negotiable
- ❌ Never use a paid API key or enter card details anywhere in this project.
- ✅ Only use: Groq free tier, Gemini free tier, GitHub free API (public repos), Docker (free/local), Tavily free tier (only if we add web search later).
- ✅ If a tool/library requires payment for anything we need, stop and find a free alternative before proceeding.

## 2. Security Rules
- ❌ Never commit `.env` or any file containing an API key to Git.
- ✅ `.gitignore` must include `.env`, `__pycache__/`, `*.db`, `sandbox_repos/` (unless intentionally versioned).
- ✅ All test/patch execution on target repo code must happen inside a Docker container — never run untrusted code directly on the host machine.
- ✅ Never apply a generated patch directly to the original repo folder — always work on a copy until verified.

## 3. Code Style Rules
- ✅ Every function should have a short docstring explaining what it does (important since the builder is a beginner — future-you needs this).
- ✅ Keep functions small and single-purpose. If a function is doing 3 things, split it into 3 functions.
- ✅ Use clear, descriptive variable names over short/clever ones (`failing_tests` not `ft`).
- ✅ Add inline comments for anything non-obvious — assume the reader is a beginner (because you are one right now, and future-you will thank present-you).

## 4. Git Rules
- ✅ Commit often, with descriptive messages (`feat: add GitHub diff fetcher tool`, not `update stuff`).
- ✅ Don't squash your whole project into one commit — a clean commit history is part of what makes this look professional on your resume/GitHub.
- ✅ Create a new branch for each phase if possible (`phase-1-ingestion`, `phase-2-test-runner`, etc.), merge into `main` when a phase is working.

## 5. Agent Design Rules (for the AutoReviewer system itself)
- ✅ Every retry loop must have a hard cap (default: 3 attempts) — no infinite loops.
- ✅ Every agent's output should be structured (JSON), not free-form text, wherever it's consumed by another step.
- ✅ Log every step's input/output to SQLite — the reasoning trace is a core feature, not an afterthought.
- ❌ Don't let the Fix Agent apply patches without going through the Verification Loop first.

## 6. Rules for the AI Coding Assistant (Antigravity / Claude) Helping Build This
- ✅ Explain every step in plain English — assume no prior coding knowledge unless told otherwise.
- ✅ Before running a command that installs something or changes files, briefly say what it does and why.
- ✅ Prefer "Plan mode" / step-by-step confirmation over silently making large autonomous changes, especially in early phases.
- ✅ Do not skip steps or assume something is "obvious" — spell it out.
- ✅ When something fails, show the actual error message and explain it in simple terms before proposing a fix.
- ❌ Do not introduce a paid tool/library/service without explicitly flagging it first.

## 7. Testing Rules
- ✅ Every phase must end with a working, testable deliverable before moving to the next phase (see `phases.md`).
- ✅ Seeded demo repos must have a known, verifiable "correct" fix so we can confirm the agent's output is actually right — not just plausible-looking.
