# AutoReviewer — Autonomous Code Review & Bug-Fix Agent

> A multi-agent system that reviews a GitHub Pull Request, runs the test suite in a sandbox, diagnoses failures, generates a patch, verifies the fix, and reports back — with zero paid APIs.

## Status
🚧 In development — currently in **Phase 0: Setup & Foundations**

## What this project does
Given a GitHub repo + Pull Request, AutoReviewer will:
1. Fetch the diff and changed files
2. Statically review the code (bugs, style, security, missing tests)
3. Run the existing test suite inside a Docker sandbox
4. Diagnose the root cause of any failures
5. Generate and apply a fix
6. Re-run tests to verify the fix actually works (self-correcting loop)
7. Post a structured report as a PR comment or open a fix branch

See `prd.md` for detailed requirements, `architecture.md` for system design, and `phases.md` for the build roadmap.

## Tech Stack (100% free tier)
- **LLM:** Groq API (Llama 3.3 70B) — free
- **Agent orchestration:** LangGraph (Python)
- **Version control access:** GitHub REST API (PyGithub)
- **Sandbox:** Docker (local, free)
- **Test framework (target repos):** pytest
- **Backend:** FastAPI
- **Dashboard:** Streamlit
- **Storage:** SQLite
- **IDE:** Google Antigravity

## Project Structure
```
autoreviewer/
├── README.md
├── prd.md
├── architecture.md
├── rules.md
├── phases.md
├── memory.md
├── .env                  # API keys (never committed)
├── .gitignore
├── requirements.txt
├── src/
│   ├── agents/           # ingestion, analysis, diagnosis, fix, reporting agents
│   ├── tools/            # github_tool.py, test_runner_tool.py, patch_tool.py
│   ├── graph/            # LangGraph state machine definition
│   └── app.py            # FastAPI entrypoint
├── dashboard/
│   └── streamlit_app.py
├── sandbox_repos/        # local test repos with seeded bugs (git-ignored or separate repos)
└── data/
    └── autoreviewer.db   # SQLite run history
```

## How to run (filled in as we build each phase)
Instructions will be added at the end of each phase. Nothing to run yet — we're still in Phase 0.

## Author
Built as a portfolio project to demonstrate agentic AI system design ahead of joining Walmart as a Software Engineer.
