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


def post_pr_comment(repo_full_name: str, pr_number: int, comment_body: str):
    """
    Post a comment on a pull request. This is a real action taken via the
    GitHub API — not just printing text to a terminal.

    Args:
        repo_full_name: e.g. "your-username/demo-buggy-inventory"
        pr_number: the PR number to comment on
        comment_body: markdown text to post as the comment
    """
    token = os.getenv("GITHUB_TOKEN")
    gh = Github(token)
    repo = gh.get_repo(repo_full_name)
    pr = repo.get_pull(pr_number)
    pr.create_issue_comment(comment_body)


def open_fix_pr(
    repo_full_name: str,
    base_branch: str,
    fixed_files: dict,
    branch_name: str,
    pr_title: str,
    pr_body: str,
) -> str:
    """
    Create a new branch from base_branch, write the corrected file contents
    to it (via the GitHub Contents API — no local git push needed, since
    we're already authenticated with the same token used everywhere else),
    and open a pull request against base_branch.

    Args:
        repo_full_name: e.g. "your-username/demo-buggy-inventory"
        base_branch: the branch to base the fix on and open the PR against (e.g. "main")
        fixed_files: dict of {relative_path: corrected_content}
                     (use file_tool.read_source_files() on the final fixed
                     copy to get this)
        branch_name: name for the new branch, e.g. "autoreviewer-fix-1"
        pr_title: title for the new pull request
        pr_body: markdown body for the new pull request (e.g. from report_formatter.build_report())

    Returns:
        The URL of the newly created pull request.
    """
    token = os.getenv("GITHUB_TOKEN")
    gh = Github(token)
    repo = gh.get_repo(repo_full_name)

    base_ref = repo.get_git_ref(f"heads/{base_branch}")
    base_sha = base_ref.object.sha

    repo.create_git_ref(ref=f"refs/heads/{branch_name}", sha=base_sha)

    for path, content in fixed_files.items():
        try:
            existing = repo.get_contents(path, ref=branch_name)
            repo.update_file(path, f"fix: AutoReviewer update to {path}", content, existing.sha, branch=branch_name)
        except Exception:
            repo.create_file(path, f"fix: AutoReviewer add {path}", content, branch=branch_name)

    pr = repo.create_pull(title=pr_title, body=pr_body, head=branch_name, base=base_branch)
    return pr.html_url