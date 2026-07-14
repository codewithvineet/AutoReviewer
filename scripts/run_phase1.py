"""
run_phase1.py — Phase 1 test script.
Fetches a real PR from GitHub, runs the static Analysis Agent on it,
prints the structured review, and saves it to SQLite.

Run with:  uv run scripts/run_phase1.py
"""

import json
from app.tools.github_tool import get_pr_diff
from app.agents.analysis_agent import analyze_diff
from app.storage import init_db, save_review

# ---- EDIT THESE TWO VALUES ----
REPO_FULL_NAME = "codewithvineet/demo-buggy-inventory"  
PR_NUMBER = 1                                          
# --------------------------------


def main():
    init_db()

    print(f"Fetching PR #{PR_NUMBER} from {REPO_FULL_NAME}...")
    pr_data = get_pr_diff(REPO_FULL_NAME, PR_NUMBER)

    print(f"\nPR Title: {pr_data['title']}")
    print(f"Files changed: {[f['filename'] for f in pr_data['files']]}")

    print("\nRunning static analysis agent (this calls Groq, may take a few seconds)...")
    review = analyze_diff(pr_data)

    print("\n--- STATIC REVIEW RESULT ---")
    print(json.dumps(review, indent=2))

    save_review(REPO_FULL_NAME, PR_NUMBER, pr_data["title"], review)
    print("\nSaved to logs/autoreviewer.db")


if __name__ == "__main__":
    main()