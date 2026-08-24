"""SQLite connection helpers."""

from __future__ import annotations

import sqlite3
from pathlib import Path


def connect(database_path: Path) -> sqlite3.Connection:
    """Create a SQLite connection with production-friendly defaults."""

    connection = sqlite3.connect(database_path, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def execute_sql_file(connection: sqlite3.Connection, sql_path: Path) -> None:
    """Execute a SQL script from disk."""

    connection.executescript(sql_path.read_text(encoding="utf-8"))
    connection.commit()

