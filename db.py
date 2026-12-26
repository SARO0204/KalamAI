"""SQLite persistence for KalamAI field scan logs."""

from pathlib import Path
import sqlite3

import pandas as pd


DB_PATH = Path(__file__).with_name("kalamai.db")


def init_db() -> None:
    """Create the field scan log table if it does not already exist."""
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS field_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                plot_name TEXT NOT NULL,
                modality TEXT NOT NULL,
                status TEXT NOT NULL,
                severity_score REAL NOT NULL,
                summary TEXT NOT NULL
            )
            """
        )


def log_scan(
    plot_name: str,
    modality: str,
    status: str,
    severity_score: float,
    summary: str,
) -> None:
    """Insert one field scan record."""
    init_db()
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute(
            """
            INSERT INTO field_logs
                (plot_name, modality, status, severity_score, summary)
            VALUES (?, ?, ?, ?, ?)
            """,
            (plot_name, modality, status, severity_score, summary),
        )


def get_recent_logs(limit: int = 20) -> pd.DataFrame:
    """Return the newest scan records as a DataFrame."""
    init_db()
    with sqlite3.connect(DB_PATH) as connection:
        return pd.read_sql_query(
            """
            SELECT id, timestamp, plot_name, modality, status, severity_score, summary
            FROM field_logs
            ORDER BY id DESC
            LIMIT ?
            """,
            connection,
            params=(limit,),
        )


def clear_logs() -> None:
    """Delete all field scan records."""
    init_db()
    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("DELETE FROM field_logs")
