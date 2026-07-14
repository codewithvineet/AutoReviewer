"""
github_tool.py — fetches PR data from GitHub.
This is a TOOL, not an LLM call — it just talks to the GitHub API directly.
"""

import os
from github import Github
from dotenv import load_dotenv

load_dotenv()


def get_pr_diff(repo_full_name: str, pr_number: int) -> dict:
    """
    Fetch a pull request's title, description, and changed files (with diffs)
    from GitHub.

    Args:
        repo_full_name: e.g. "your-username/demo-buggy-inventory"
        pr_number: the PR number as shown in the GitHub URL

    Returns:
        A dict with: title, body, base_sha, head_sha, and a list of files,
        where each file has: filename, status, patch (the diff text),
        additions, deletions.
    """
    token = os.getenv("GITHUB_TOKEN")
    if not token:
        raise ValueError("GITHUB_TOKEN not found in .env — check your .env file")

    gh = Github(token)
    repo = gh.get_repo(repo_full_name)
    pr = repo.get_pull(pr_number)

    files = []
    for f in pr.get_files():
        files.append({
            "filename": f.filename,
            "status": f.status,          # e.g. "modified", "added", "removed"
            "patch": f.patch,            # the actual diff text for this file
            "additions": f.additions,
            "deletions": f.deletions,
        })

    return {
        "title": pr.title,
        "body": pr.body or "",
        "base_sha": pr.base.sha,
        "head_sha": pr.head.sha,
        "files": files,
    }


def get_file_content(repo_full_name: str, path: str, ref: str) -> str:
    """
    Fetch the full content of a single file at a specific commit/branch.
    Useful when the diff alone doesn't give the LLM enough surrounding context.

    Args:
        repo_full_name: e.g. "your-username/demo-buggy-inventory"
        path: file path within the repo, e.g. "src/inventory.py"
        ref: branch name or commit SHA to fetch the file from
    """
    token = os.getenv("GITHUB_TOKEN")
    gh = Github(token)
    repo = gh.get_repo(repo_full_name)
    file_content = repo.get_contents(path, ref=ref)
    return file_content.decoded_content.decode("utf-8")