"""
Clones a repo and runs its pytest suite inside a disposable Docker container.
"""

import subprocess
import tempfile
import os
import re


def _host_path(local_path: str) -> str:
    """
    Translate a path as seen inside this app's own container into the
    equivalent path on the host machine, so the host's Docker daemon
    (reached via the mounted docker.sock) can mount it into a sibling
    container. No-op when running natively outside Docker.
    """
    host_workspace = os.environ.get("HOST_WORKSPACE_DIR")
    container_workspace = os.environ.get("AUTOREVIEWER_WORKSPACE")
    if host_workspace and container_workspace and local_path.startswith(container_workspace):
        rel = os.path.relpath(local_path, container_workspace)
        return os.path.join(host_workspace, rel)
    return os.path.abspath(local_path)


def clone_repo(repo_url: str, ref: str = "main") -> str:
    """Clone a repo/branch into a fresh temp folder and return its local path."""
    workspace_dir = os.environ.get("AUTOREVIEWER_WORKSPACE", tempfile.gettempdir())
    os.makedirs(workspace_dir, exist_ok=True)
    dest = tempfile.mkdtemp(prefix="autoreviewer_", dir=workspace_dir)

    result = subprocess.run(
        ["git", "clone", "--branch", ref, "--single-branch", repo_url, dest],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"git clone failed (exit code {result.returncode}).\n"
            f"URL tried: {repo_url}\n"
            f"Branch tried: {ref}\n"
            f"Git's error message:\n{result.stderr}"
        )
    return dest


def run_tests_in_docker(local_repo_path: str, timeout_seconds: int = 120) -> dict:
    """
    Run pytest inside a disposable python:3.12-slim container, mounting
    only the cloned repo. Returns pass/fail status, output, and the
    names of any failing tests.
    """
    docker_cmd = [
        "docker", "run", "--rm",
        "-v", f"{_host_path(local_repo_path)}:/app",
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

    failing_tests = re.findall(r"^(\S+)\s+FAILED", result.stdout, re.MULTILINE)

    return {
        "passed": result.returncode == 0,
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
        "failing_tests": failing_tests,
    }