"""
run_phase3.py — Phase 3 test script.
Clones your demo repo, runs tests to find failures, diagnoses the root
cause of each failing test, generates a fix, applies it to a COPY of the
repo, and re-runs tests on that copy to check if the fix actually worked.

Note: this phase does ONE fix attempt and ONE re-check. Phase 4 will wrap
this in a proper retry loop (if the fix doesn't fully work, try again).

Run with:  uv run scripts/run_phase3.py
"""

import json
from app.tools.test_runner_tool import clone_repo, run_tests_in_docker
from app.tools.file_tool import read_source_files
from app.tools.patch_tool import apply_fix_to_copy
from app.agents.diagnosis_agent import diagnose_failures
from app.agents.fix_agent import generate_fix

# ---- EDIT THIS VALUE ----
REPO_CLONE_URL = "https://github.com/codewithvineet/demo-buggy-inventory.git"
BRANCH = "main"
# --------------------------


def main():
    print(f"Cloning {REPO_CLONE_URL} (branch: {BRANCH})...")
    local_path = clone_repo(REPO_CLONE_URL, ref=BRANCH)

    print("\nRunning tests to find failures...")
    test_results = run_tests_in_docker(local_path)
    print(f"Failing tests: {test_results['failing_tests']}")

    if test_results["passed"]:
        print("All tests already pass — nothing to fix!")
        return

    print("\nReading source files for context...")
    source_files = read_source_files(local_path)
    print(f"Read files: {list(source_files.keys())}")

    print("\nDiagnosing failures (calling Groq)...")
    diagnosis = diagnose_failures(test_results, source_files)
    print("\n--- DIAGNOSIS ---")
    print(json.dumps(diagnosis, indent=2))

    print("\nGenerating fix (calling Groq)...")
    fix = generate_fix(diagnosis, source_files)
    print(f"\nFix proposed for files: {[f['file'] for f in fix['fixes']]}")
    print("\n--- CORRECTED FILE CONTENT (for inspection) ---")
    for f in fix["fixes"]:
        print(f"\n>>> {f['file']} <<<")
        print(f["corrected_content"])

    print("\nApplying fix to a COPY of the repo (original left untouched)...")
    fixed_copy_path = apply_fix_to_copy(local_path, fix)
    print(f"Fix applied at: {fixed_copy_path}")

    print("\nRe-running tests on the fixed copy to verify...")
    verify_results = run_tests_in_docker(fixed_copy_path)

    print("\n--- VERIFICATION RESULT ---")
    print(f"All tests passed after fix: {verify_results['passed']}")
    print(f"Exit code: {verify_results['exit_code']}")
    if not verify_results["passed"]:
        print(f"Still failing (regex-matched): {verify_results['failing_tests']}")
        print("\n--- FULL VERIFICATION STDOUT (for debugging) ---")
        print(verify_results["stdout"])
        if verify_results["stderr"]:
            print("\n--- FULL VERIFICATION STDERR (for debugging) ---")
            print(verify_results["stderr"])
    else:
        print("Success! The agent diagnosed and fixed all bugs end-to-end.")


if __name__ == "__main__":
    main()