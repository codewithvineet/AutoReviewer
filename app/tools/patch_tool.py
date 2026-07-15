"""
patch_tool.py — applies the Fix Agent's proposed changes to a COPY of the
repo, never the original clone, until the fix has been verified by
re-running the tests. This is a TOOL, not an LLM call.
"""

import os
import shutil


def apply_fix_to_copy(local_repo_path: str, fix: dict) -> str:
    """
    Copy the repo to a new folder and write the corrected file contents
    into that copy. The original clone at local_repo_path is left untouched.

    Args:
        local_repo_path: path to the original cloned repo
        fix: the dict returned by fix_agent.generate_fix()

    Returns:
        The path to the new copy with fixes applied.
    """
    copy_path = local_repo_path.rstrip("/") + "_fix_attempt"

    if os.path.exists(copy_path):
        shutil.rmtree(copy_path)
    shutil.copytree(local_repo_path, copy_path)

    for file_fix in fix.get("fixes", []):
        file_path = os.path.join(copy_path, file_fix["file"])
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, "w") as f:
            f.write(file_fix["corrected_content"])

    return copy_path