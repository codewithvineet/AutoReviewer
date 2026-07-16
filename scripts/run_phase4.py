"""
run_phase4.py — Phase 4 test script.
Clones your demo repo and runs the FULL self-correcting verification loop:
diagnose -> fix -> verify -> retry (up to 3 times) if still failing.
Also saves the complete run (every attempt) to SQLite.

Run with:  uv run scripts/run_phase4.py
"""

import json
from app.tools.test_runner_tool import clone_repo
from app.verification_loop import run_verification_loop
from app.storage import init_db, save_verification_run

# ---- EDIT THIS VALUE ----
REPO_CLONE_URL = "https://github.com/codewithvineet/demo-buggy-inventory.git"
BRANCH = "main"
# --------------------------


def main():
    init_db()

    print(f"Cloning {REPO_CLONE_URL} (branch: {BRANCH})...")
    local_path = clone_repo(REPO_CLONE_URL, ref=BRANCH)

    result = run_verification_loop(local_path, max_retries=3)

    print("\n" + "=" * 50)
    print("FINAL RESULT")
    print("=" * 50)
    print(f"Status: {result['final_status']}")
    print(f"Total attempts used: {len(result['attempts'])}")

    for attempt in result["attempts"]:
        print(f"\n--- Attempt {attempt['attempt_number']} ---")
        print(f"  Files changed: {attempt['fixed_files']}")
        print(f"  Passed: {attempt['passed']}")
        if not attempt["passed"]:
            print(f"  Still failing: {attempt['failing_tests']}")

    save_verification_run(REPO_CLONE_URL, BRANCH, result)
    print("\nFull run saved to logs/autoreviewer.db")


if __name__ == "__main__":
    main()