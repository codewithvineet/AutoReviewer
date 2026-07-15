"""
file_tool.py — reads local source files from a cloned repo so we can hand
their full content to the LLM as context (diffs/tracebacks alone often
don't give the model enough surrounding code to reason correctly).
"""

import os


def read_source_files(local_repo_path: str, source_dir: str = "src") -> dict:
    """
    Read all .py files under a given source directory inside a cloned repo.

    Args:
        local_repo_path: path to the locally cloned repo
        source_dir: subfolder to read from (default "src")

    Returns:
        A dict of {relative_path: file_content_string}
        e.g. {"src/inventory.py": "def apply_discount(...): ..."}
    """
    files = {}
    src_path = os.path.join(local_repo_path, source_dir)

    for root, _, filenames in os.walk(src_path):
        for fname in filenames:
            if fname.endswith(".py"):
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, local_repo_path)
                with open(full_path, "r") as f:
                    files[rel_path] = f.read()

    return files