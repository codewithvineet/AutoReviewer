# 🤖 AutoReviewer

An autonomous AI-powered code review and bug-fix system that analyzes GitHub Pull Requests, executes the project's test suite inside an isolated Docker environment, diagnoses failing tests, generates code fixes, verifies them through a self-correcting retry loop, and reports the results back to GitHub.

AutoReviewer demonstrates an end-to-end agentic workflow by combining LLM reasoning with real tool execution rather than relying on a single prompt.

---

## ✨ Features

- GitHub Pull Request ingestion
- Static code analysis using an LLM
- Sandboxed test execution with Docker
- Root-cause diagnosis from real test failures
- Automatic code fix generation
- Self-correcting verification loop
- GitHub PR comments and automated fix PR creation
- Interactive Streamlit dashboard for live execution

---

## Demo

<p align="center">
  <img src="demo.gif" alt="AutoReviewer Demo" width="900"/>
</p>

Or watch the demo video here:

https://your-demo-video-link-here

---

## How it works

Given a repository and branch, AutoReviewer:

1. **Ingests** the code via the GitHub API
2. **Statically reviews** it — bugs, style issues, security concerns, missing tests (structured JSON output)
3. **Runs the real test suite** inside a disposable Docker container
4. **Diagnoses** the root cause of any failures by combining the static review with real tracebacks
5. **Generates a fix** — a full corrected file, not a fragile diff
6. **Applies the fix to a copy** of the repository (never touching the original until verified)
7. **Re-runs tests to verify** — if still failing, feeds the new failure back into diagnosis and retries (capped at 3 attempts)
8. **Reports back**: posts a structured comment on a PR and opens a new PR with the verified fix

All of this is visualized live in a Streamlit dashboard with a full reasoning trace.

## Architecture

```
GitHub Repo/PR
      │
      ▼
┌─────────────────┐
│ Ingestion +      │  GitHub API → diff, files, metadata
│ Static Analysis  │  LLM → structured JSON review
└────────┬─────────┘
         ▼
┌─────────────────┐
│ Test Runner      │  Docker (isolated, disposable container)
│ (real execution) │  → real pass/fail + tracebacks
└────────┬─────────┘
         ▼
┌─────────────────┐
│ Diagnosis Agent  │  LLM → root cause per failing test
└────────┬─────────┘
         ▼
┌─────────────────┐
│ Fix Agent        │  LLM → full corrected file (text-delimited, not JSON)
└────────┬─────────┘
         ▼
┌─────────────────┐
│ Verification     │  Apply fix to a COPY → re-run tests
│ Loop (retries)   │  Pass? done. Fail? back to Diagnosis (max 3x)
└────────┬─────────┘
         ▼
┌─────────────────┐
│ Reporting Layer  │  Deterministic report → PR comment + new fix PR
└─────────────────┘
```

Full design rationale: [`docs/architecture.md`](docs/architecture.md)

## Tech stack

| Layer | Tool |
|---|---|
| LLM | Groq API (Llama 3.3 70B) |
| Sandbox | Docker (local) |
| Test framework | pytest |
| GitHub integration | PyGithub |
| Dashboard | Streamlit |
| Storage | SQLite |
| Package manager | uv |

## Design decisions & trade-offs

- **Full-file rewrites instead of diffs.** Asking an LLM to generate a unified diff patch is fragile — small line-number/context mismatches make patches fail to apply. Returning the complete corrected file is simpler and far more reliable for files at this scale.
- **Plain-text delimiters instead of JSON mode for code generation.** Early versions asked the Fix Agent to return code inside a JSON string (`response_format={"type": "json_object"}`). This broke: files with triple-quoted docstrings and heavy newlines caused the model to mangle its own JSON escaping, silently producing empty/garbled output instead of raising a clear error. Switched to a `<<<FILE: path>>> ... <<<END FILE>>>` plain-text format, which sidesteps escaping entirely. **Lesson: use JSON mode for small structured data, plain delimited text for large code blobs.**
- **The reporting layer is deterministic, not another LLM call.** The report needs to state real facts (what failed, what changed) — letting an LLM freely rephrase real results risks it subtly misreporting something. The report is templated directly from the verification loop's actual data.
- **Docker sandboxing uses the official `python:3.12-slim` image at runtime** (mounted volume) rather than a custom-built Dockerfile — simpler, and just as isolated for this project's scope.
- **Hard-capped retry loop (3 attempts).** Prevents infinite loops and unbounded API usage if a fix genuinely can't be found; the loop reports `"unresolved"` and stops rather than looping forever.
- **Classic GitHub PAT over fine-grained tokens.** Fine-grained tokens require explicitly granting Contents/Issues/Pull-requests permissions individually — missing one causes a silent-looking 403 on specific endpoints (e.g. posting PR comments) even though other calls succeed. A classic token with the `repo` scope covers everything needed in one step.

## Project structure

```
autoreviewer/
├── docs/                    # PRD, architecture, rules, phases, memory (planning docs)
├── app/
│   ├── tools/               # github_tool, test_runner_tool, file_tool, patch_tool
│   ├── agents/               # analysis_agent, diagnosis_agent, fix_agent
│   ├── verification_loop.py  # the self-correcting retry loop
│   ├── report_formatter.py   # deterministic report builder
│   └── storage.py            # SQLite run history
├── dashboard/
│   └── streamlit_app.py      # live demo UI
├── scripts/                  # phase-by-phase test/run scripts
└── logs/                     # SQLite database
```

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/AutoReviewer.git
cd AutoReviewer
uv sync                        # installs dependencies from pyproject.toml
```

Create a `.env` file:
```
GROQ_API_KEY=your_groq_key
GITHUB_TOKEN=your_github_classic_pat_with_repo_scope
```

Make sure Docker Desktop is running, then launch the dashboard:
```bash
uv run streamlit run dashboard/streamlit_app.py
```

## Future Improvements

- LangGraph-based orchestration (currently a plain Python loop) for clearer visualized agent state
- Support for languages beyond Python/pytest
- A confidence score per fix, based on how many attempts it took and diagnosis certainty

## Author

**Vineet Kumar**

If you have questions, suggestions, or feedback, feel free to open an issue or connect with me on GitHub.