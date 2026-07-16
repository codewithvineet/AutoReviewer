"""
storage.py — simple SQLite storage for review results and run history.
"""

import sqlite3
import json
from pathlib import Path

DB_PATH = Path("logs/autoreviewer.db")


def init_db():
    """Create the database and tables if they don't already exist."""
    DB_PATH.parent.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo TEXT NOT NULL,
            pr_number INTEGER NOT NULL,
            pr_title TEXT,
            static_review TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS verification_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            repo TEXT NOT NULL,
            branch TEXT,
            final_status TEXT NOT NULL,
            num_attempts INTEGER,
            attempts_detail TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


def save_review(repo: str, pr_number: int, pr_title: str, static_review: dict):
    """Save a static review result to the database."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO reviews (repo, pr_number, pr_title, static_review) VALUES (?, ?, ?, ?)",
        (repo, pr_number, pr_title, json.dumps(static_review)),
    )
    conn.commit()
    conn.close()


def save_verification_run(repo: str, branch: str, loop_result: dict):
    """
    Save the full result of a verification loop run — including every
    attempt's diagnosis and outcome — so we have a complete reasoning
    trace to inspect later (e.g. in the Phase 6 dashboard).
    """
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """INSERT INTO verification_runs
           (repo, branch, final_status, num_attempts, attempts_detail)
           VALUES (?, ?, ?, ?, ?)""",
        (
            repo,
            branch,
            loop_result["final_status"],
            len(loop_result["attempts"]),
            json.dumps(loop_result["attempts"]),
        ),
    )
    conn.commit()
    conn.close()


def get_all_reviews():
    """Retrieve all saved reviews (useful later for the dashboard)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM reviews ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]