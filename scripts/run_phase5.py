"""
run_phase5.py — Phase 5 test script.
Runs the full verification loop, builds a report, and takes TWO real
actions on GitHub:
  1. Posts the report as a comment on an existing PR (PR_NUMBER)
  2. Opens a brand-new branch + PR against main with the actual fixed code

Run with:  uv run scripts/run_phase5.py
"""

import time
from app.tools.test_runner_tool import clone_repo
from app.tools.file_tool import read_source_files
from app.verification_loop import run_verification_loop
from app.storage import init_db, save_verification_run
from app.tools.github_tool import post_pr_comment, open_fix_pr
from app.report_formatter import build_report

# ---- EDIT THESE VALUES ----
REPO_FULL_NAME = "codewithvineet/demo-buggy-inventory"          # "username/repo" (no URL, no .git)
REPO_CLONE_URL = f"https://github.com/{REPO_FULL_NAME}.git"
BRANCH = "main"
EXISTING_PR_NUMBER = 1   # the PR from Phase 1 (attempt-fix-restock) — change if different
# -----------------------------


def main():
    init_db()

    print(f"Cloning {REPO_CLONE_URL} (branch: {BRANCH})...")
    local_path = clone_repo(REPO_CLONE_URL, ref=BRANCH)

    print("\nRunning verification loop...")
    result = run_verification_loop(local_path, max_retries=3)
    save_verification_run(REPO_CLONE_URL, BRANCH, result)

    print(f"\nFinal status: {result['final_status']}")

    print("\nBuilding report...")
    report = build_report(result)
    print("\n--- REPORT PREVIEW ---")
    print(report)

    # --- Action 1: post the report as a comment on the existing PR ---
    print(f"\nPosting report as a comment on PR #{EXISTING_PR_NUMBER}...")
    post_pr_comment(REPO_FULL_NAME, EXISTING_PR_NUMBER, report)
    print("Comment posted! Check the PR on GitHub.")

    # --- Action 2: open a brand-new branch + PR with the actual fix ---
    if result["final_status"] in ("fixed", "unresolved") and result["attempts"]:
        print("\nOpening a new branch + PR with the fixed code...")
        fixed_files = read_source_files(result["final_repo_path"])
        branch_name = f"autoreviewer-fix-{int(time.time())}"

        pr_url = open_fix_pr(
            repo_full_name=REPO_FULL_NAME,
            base_branch=BRANCH,
            fixed_files=fixed_files,
            branch_name=branch_name,
            pr_title="fix: AutoReviewer automated bug fixes",
            pr_body=report,
        )
        print(f"New fix PR opened: {pr_url}")
    else:
        print("\nNothing to fix — skipping fix-PR creation.")


if __name__ == "__main__":
    main()