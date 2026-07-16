"""
verification_loop.py — the core self-correcting loop: diagnose -> fix ->
verify -> (if still failing) retry, up to a hard cap. This is the piece
that makes AutoReviewer "agentic" rather than a single-shot script — it
observes real feedback (test results) and reflects/retries based on it.
"""

from app.tools.test_runner_tool import run_tests_in_docker
from app.tools.file_tool import read_source_files
from app.tools.patch_tool import apply_fix_to_copy
from app.agents.diagnosis_agent import diagnose_failures
from app.agents.fix_agent import generate_fix

MAX_RETRIES = 3


def run_verification_loop(local_repo_path: str, max_retries: int = MAX_RETRIES) -> dict:
    """
    Args:
        local_repo_path: path to a freshly cloned repo
                         (use test_runner_tool.clone_repo() to get this)
        max_retries: hard cap on fix attempts — prevents infinite loops
                     and unbounded API usage

    Returns:
        {
            "final_status": "already_passing" | "fixed" | "unresolved",
            "attempts": [
                {
                    "attempt_number": int,
                    "diagnosis": dict,
                    "fixed_files": [str, ...],
                    "passed": bool,
                    "failing_tests": [str, ...],
                },
                ...
            ],
            "final_repo_path": path to the final (best) copy of the repo
        }
    """
    attempts = []
    current_path = local_repo_path

    print("Running initial test check...")
    test_results = run_tests_in_docker(current_path)

    if test_results["passed"]:
        return {
            "final_status": "already_passing",
            "attempts": [],
            "final_repo_path": current_path,
        }

    for attempt_number in range(1, max_retries + 1):
        print(f"\n=== Attempt {attempt_number}/{max_retries} ===")

        source_files = read_source_files(current_path)

        print("Diagnosing (calling Groq)...")
        diagnosis = diagnose_failures(test_results, source_files)

        print("Generating fix (calling Groq)...")
        fix = generate_fix(diagnosis, source_files)

        print("Applying fix to a new copy...")
        new_path = apply_fix_to_copy(current_path, fix)

        print("Re-running tests...")
        test_results = run_tests_in_docker(new_path)

        attempts.append({
            "attempt_number": attempt_number,
            "diagnosis": diagnosis,
            "fixed_files": [f["file"] for f in fix["fixes"]],
            "passed": test_results["passed"],
            "failing_tests": test_results["failing_tests"],
        })

        # Each retry builds on TOP of the previous attempt's copy, rather
        # than starting over from scratch — so fixes accumulate.
        current_path = new_path

        if test_results["passed"]:
            print(f"All tests passed after attempt {attempt_number}!")
            return {
                "final_status": "fixed",
                "attempts": attempts,
                "final_repo_path": current_path,
            }

        print(f"Still failing after attempt {attempt_number}: {test_results['failing_tests']}")

    print(f"\nGave up after {max_retries} attempts — some tests still failing.")
    return {
        "final_status": "unresolved",
        "attempts": attempts,
        "final_repo_path": current_path,
    }