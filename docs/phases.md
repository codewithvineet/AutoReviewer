# Phases — AutoReviewer Build Roadmap

Check off items as you complete them. Each phase should end with a working, demoable deliverable — don't move to the next phase until the current one's deliverable actually works.

## Phase 0 — Setup & Foundations
- [ ] Python installed and verified (`python --version`)
- [ ] Git installed and configured (name + email)
- [ ] GitHub account ready + Personal Access Token created
- [ ] Groq API key created and free-tier confirmed working
- [ ] Docker Desktop installed and verified (`docker run hello-world`)
- [ ] Antigravity IDE installed and project folder opened
- [ ] Project folder structure created
- [ ] Git repo initialized, `.gitignore` set up, first commit made
- [ ] `.env` file created with API keys (not committed)
- [ ] 2-3 seeded-bug demo repositories created on GitHub
- [ ] Basic "hello world" test: call Groq API from Python and print a response
- [ ] Basic test: fetch a public repo's file list via GitHub API

**Deliverable:** All tools installed and verified working; demo repos exist; a tiny script proves Groq API + GitHub API both work from your machine.

## Phase 1 — Ingestion + Static Analysis Agent
- [ ] `github_tool.py`: fetch PR diff + changed files given repo + PR number
- [ ] Analysis Agent prompt built — structured JSON output (bugs, style, security, missing tests)
- [ ] Results stored in SQLite
- [ ] Tested against at least 2 seeded-bug PRs

**Deliverable:** Given a PR URL, get back a structured static review report.

## Phase 2 — Test Execution Tool
- [ ] Dockerfile for sandboxed test execution
- [ ] `test_runner_tool.py`: clone repo into container, run pytest, capture structured results
- [ ] Tested against seeded repos (confirm it correctly reports pass/fail + tracebacks)

**Deliverable:** Given a repo, get real pass/fail test results back programmatically.

## Phase 3 — Diagnosis + Fix Agent
- [x] Diagnosis Agent prompt (combines static review + test failures → root cause)
- [x] Fix Agent prompt (generates corrected file content — switched from diff format to full-file, and from JSON mode to a text-delimiter format after debugging a JSON-escaping issue)
- [x] `patch_tool.py`: safely parse and apply the patch to a copy of the repo

**Deliverable:** Given failing tests, the agent proposes and applies a concrete fix. ✅ Verified: 8/8 tests pass after fix.

## Phase 4 — Verification Loop
- [x] Loop: apply patch → re-run tests → pass = done, fail = back to Diagnosis Agent
- [x] Hard cap on retries (default 3), logged clearly when cap is hit
- [x] All attempts logged to SQLite (patch tried, result, reasoning)

**Deliverable:** A working self-correcting loop with bounded retries. ✅ Verified with both a forced-retry scenario and a forced-failure scenario, plus a real run (fixed in 1 attempt).

## Phase 5 — Reporting / Action Layer
- [x] Post structured PR comment via GitHub API
- [x] Open a new branch + PR with the fix
- [x] Report includes: what was found, what was tried, what worked, confidence level

**Deliverable:** The agent takes a real action on GitHub, not just generates text. ✅ Verified: posted a real comment on PR #1, opened real fix PR #2.

## Phase 6 — Demo Dashboard
- [x] Streamlit app: input repo + PR URL
- [x] Live progress display (which phase/agent is active)
- [x] Step-by-step reasoning trace shown
- [x] Final diff + test results shown side by side

**Deliverable:** A live, demoable product you can screen-share in an interview. ✅ Confirmed working.

## Phase 7 — Polish, Docs & Resume Packaging
- [ ] README finalized with architecture diagram + screenshots/GIF
- [ ] 2-3 min demo video recorded
- [ ] "Design Decisions & Trade-offs" section written
- [ ] Clean, meaningful commit history confirmed
- [ ] Resume bullet point written
- [ ] Project pinned on GitHub profile, link added to resume/LinkedIn

**Deliverable:** A polished, shareable, interview-ready project.