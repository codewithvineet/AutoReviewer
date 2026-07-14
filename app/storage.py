"""
storage.py — simple SQLite storage for review results and run history.
"""

import sqlite3
import json
from pathlib import Path

DB_PATH = Path("logs/autoreviewer.db")


def init_db():
    """Create the database and table if they don't already exist."""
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


def get_all_reviews():
    """Retrieve all saved reviews (useful later for the dashboard)."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM reviews ORDER BY created_at DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]