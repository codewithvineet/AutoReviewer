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


def run_verification_loop(local_repo_path: str, max_retries: int = MAX_RETRIES, log_fn=print) -> dict:
    """
    Args:
        local_repo_path: path to a freshly cloned repo
                         (use test_runner_tool.clone_repo() to get this)
        max_retries: hard cap on fix attempts — prevents infinite loops
                     and unbounded API usage
        log_fn: a function called with a single string message at each
                step (defaults to `print`, for CLI scripts). Pass a custom
                function here — e.g. from the Streamlit dashboard — to show
                live progress in a UI instead of the terminal.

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

    log_fn("Running initial test check...")
    test_results = run_tests_in_docker(current_path)

    if test_results["passed"]:
        log_fn("All tests already passing — nothing to fix.")
        return {
            "final_status": "already_passing",
            "attempts": [],
            "final_repo_path": current_path,
        }

    for attempt_number in range(1, max_retries + 1):
        log_fn(f"=== Attempt {attempt_number}/{max_retries} ===")

        source_files = read_source_files(current_path)

        log_fn("Diagnosing (calling Groq)...")
        diagnosis = diagnose_failures(test_results, source_files)

        log_fn("Generating fix (calling Groq)...")
        fix = generate_fix(diagnosis, source_files)

        log_fn("Applying fix to a new copy...")
        new_path = apply_fix_to_copy(current_path, fix)

        log_fn("Re-running tests...")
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
            log_fn(f"All tests passed after attempt {attempt_number}!")
            return {
                "final_status": "fixed",
                "attempts": attempts,
                "final_repo_path": current_path,
            }

        log_fn(f"Still failing after attempt {attempt_number}: {test_results['failing_tests']}")

    log_fn(f"Gave up after {max_retries} attempts — some tests still failing.")
    return {
        "final_status": "unresolved",
        "attempts": attempts,
        "final_repo_path": current_path,
    }