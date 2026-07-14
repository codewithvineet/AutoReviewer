# Architecture — AutoReviewer

## 1. High-Level Flow

```
 GitHub PR/Repo URL
        │
        ▼
┌───────────────────┐
│ 1. Ingestion Agent │  → calls GitHub API tool → fetches diff, file contents, metadata
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 2. Analysis Agent  │  → LLM call → structured JSON: bugs, style issues,
│   (static review)  │     security concerns, missing test coverage
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 3. Test Runner     │  → NOT an LLM call → real tool → clones repo into
│    Tool (Docker)   │     Docker container, runs pytest, captures results
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 4. Diagnosis Agent │  → LLM call → combines static findings + test
│                    │     tracebacks → root cause explanation
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 5. Fix Agent       │  → LLM call → generates a unified diff patch
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 6. Verification    │  → applies patch to a COPY of the repo → re-runs
│    Loop             │     Test Runner Tool → pass? done. fail? loop back
│                    │     to step 4 (max 3 retries)
└─────────┬──────────┘
          ▼
┌───────────────────┐
│ 7. Reporting Agent │  → GitHub API tool → posts PR comment OR opens a
│                    │     new branch + PR with the fix and full trace
└────────────────────┘
```

This is a **plan → act → observe → reflect → retry** loop — the core pattern of "agentic AI" as opposed to a single prompt-response call.

## 2. Why LangGraph
LangGraph models the whole flow above as a **graph of nodes and edges**, where each node is either an LLM call (Analysis, Diagnosis, Fix, Reporting agents) or a deterministic tool call (Test Runner, GitHub API). It lets us:
- Explicitly define the loop (Verification → back to Diagnosis) with a retry counter in shared state
- Persist state across steps (so every agent sees what happened before it)
- Visualize the graph — great for a resume/demo screenshot

## 3. Tech Stack

| Layer | Tool | Cost | Notes |
|---|---|---|---|
| LLM | Groq API (`llama-3.3-70b-versatile`) | Free | Primary model, fast inference |
| LLM (backup) | Gemini 2.0 Flash API | Free | Fallback if Groq rate-limited |
| Agent orchestration | LangGraph (Python) | Free | Defines the node graph + state |
| Git/PR access | GitHub REST API via `PyGithub` | Free (public repos) | Fetch diffs, post comments, open PRs |
| Sandbox execution | Docker Desktop | Free | Isolated container to run untrusted code/tests safely |
| Test framework | pytest | Free | Used inside our seeded demo repos |
| Patch handling | `unidiff` + `git apply` | Free | Parse/apply LLM-generated diffs |
| Backend API | FastAPI | Free | Wraps the LangGraph app as an HTTP service |
| Dashboard | Streamlit | Free | Shows live reasoning trace for demos |
| Storage | SQLite | Free | Stores run history, patches, verdicts |
| IDE | Google Antigravity | Free (preview) | Agent-assisted development environment |

## 4. Data Flow / State Object
A single shared state object flows through the LangGraph graph. Roughly:

```json
{
  "repo_url": "...",
  "pr_number": 12,
  "diff": "...",
  "static_review": { "bugs": [...], "style_issues": [...], "security": [...], "missing_tests": [...] },
  "test_results": { "passed": false, "failing_tests": [...], "traceback": "..." },
  "diagnosis": "...",
  "proposed_patch": "...",
  "verification_attempts": 1,
  "final_status": "fixed" | "unresolved",
  "report": "..."
}
```

## 5. Security / Safety Design Decisions
- All code execution happens **inside Docker containers**, never on the host machine directly.
- Patches are applied to a **copy** of the repo, never the original working directory, until verified.
- Retry loop is **hard-capped** (default: 3 attempts) to avoid infinite loops burning API quota.
- API keys are stored in a `.env` file, excluded from Git via `.gitignore` — never hardcoded.

## 6. Folder Structure
(See `README.md` for the full tree.)

## 7. Deployment (for demo purposes only)
No cloud deployment needed for MVP — everything runs locally:
- FastAPI backend on `localhost:8000`
- Streamlit dashboard on `localhost:8501`
- Docker containers spun up on-demand for test execution
