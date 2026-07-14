"""
run_phase2.py — Phase 2 test script.
Clones your demo repo and runs its test suite inside an isolated Docker
container, then prints the structured results.

Run with:  uv run scripts/run_phase2.py
"""

from app.tools.test_runner_tool import clone_repo, run_tests_in_docker

# ---- EDIT THIS VALUE ----
REPO_CLONE_URL = "https://github.com/codewithvineet/demo-buggy-inventory.git"
BRANCH = "main"  # test against main first (the repo WITH all 5 bugs)
# --------------------------


def main():
    print(f"Cloning {REPO_CLONE_URL} (branch: {BRANCH})...")
    local_path = clone_repo(REPO_CLONE_URL, ref=BRANCH)
    print(f"Cloned to: {local_path}")

    print("\nRunning tests inside Docker container (this may take 10-30 seconds "
          "the first time, since it needs to download the python:3.12-slim image)...")
    results = run_tests_in_docker(local_path)

    print("\n--- TEST RESULTS ---")
    print(f"All passed: {results['passed']}")
    print(f"Exit code: {results['exit_code']}")
    print(f"Failing tests ({len(results['failing_tests'])}):")
    for test_name in results["failing_tests"]:
        print(f"  - {test_name}")

    print("\n--- FULL STDOUT (for debugging) ---")
    print(results["stdout"])

    if results["stderr"]:
        print("\n--- STDERR ---")
        print(results["stderr"])


if __name__ == "__main__":
    main()