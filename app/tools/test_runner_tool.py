"""
test_runner_tool.py — clones a repo and runs its pytest suite inside an
isolated, disposable Docker container. This is a TOOL, not an LLM call —
pure deterministic execution. The agent uses this to get REAL test results
instead of guessing whether code works.
"""

import subprocess
import tempfile
import os
import re


def clone_repo(repo_url: str, ref: str = "main") -> str:
    """
    Clone a git repo into a fresh temporary folder on your machine.
    This is just a normal git clone — NOT inside Docker yet. The Docker
    isolation happens in run_tests_in_docker(), which only ever touches
    this cloned copy, never your real project folders.

    Args:
        repo_url: HTTPS clone URL, e.g. "https://github.com/you/demo-buggy-inventory.git"
        ref: branch name to check out (e.g. "main" or "attempt-fix-restock")

    Returns:
        The local filesystem path to the cloned repo.
    """
    dest = tempfile.mkdtemp(prefix="autoreviewer_")
    subprocess.run(
        ["git", "clone", "--branch", ref, "--single-branch", repo_url, dest],
        check=True,
        capture_output=True,
        text=True,
    )
    return dest


def run_tests_in_docker(local_repo_path: str, timeout_seconds: int = 120) -> dict:
    """
    Run the repo's pytest suite inside a disposable, isolated Docker container.

    How the isolation works:
    - We start a fresh, official `python:3.12-slim` container
    - We mount ONLY the cloned repo folder into it (as /app)
    - The container installs the repo's own requirements and runs pytest
    - When it's done, the container is destroyed (`--rm`) — nothing persists,
      and the container never had access to anything on your machine except
      that one mounted folder.

    Args:
        local_repo_path: path to a locally cloned copy of the repo
                          (use clone_repo() to get this)
        timeout_seconds: max time to allow the container to run before
                          giving up (safety net against infinite loops)

    Returns:
        {
            "passed": bool,               # True if ALL tests passed
            "exit_code": int,              # pytest's raw exit code
            "stdout": str,                 # full test output
            "stderr": str,                 # any error output
            "failing_tests": [str, ...],   # names of tests that failed
        }
    """
    docker_cmd = [
        "docker", "run", "--rm",
        "-v", f"{os.path.abspath(local_repo_path)}:/app",
        "-w", "/app",
        "python:3.12-slim",
        "sh", "-c",
        "pip install --quiet --disable-pip-version-check -r requirements.txt "
        "&& pytest tests/ -v",
    ]

    try:
        result = subprocess.run(
            docker_cmd,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired:
        return {
            "passed": False,
            "exit_code": -1,
            "stdout": "",
            "stderr": f"Test run timed out after {timeout_seconds} seconds.",
            "failing_tests": [],
        }

    # Parses lines like: "tests/test_inventory.py::test_apply_discount_basic FAILED   [ 12%]"
    failing_tests = re.findall(r"^(\S+)\s+FAILED", result.stdout, re.MULTILINE)

    return {
        "passed": result.returncode == 0,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "failing_tests": failing_tests,
    }