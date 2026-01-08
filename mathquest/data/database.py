"""Database connection and schema management."""

import sqlite3
from pathlib import Path
from typing import Optional


class Database:
    """Database connection and schema management.

    Handles SQLite connection lifecycle and ensures the schema
    is properly initialized. Supports both file-based and in-memory
    databases for testing.
    """

    SCHEMA = """
    -- User profile (single user for MVP)
    CREATE TABLE IF NOT EXISTS profile (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        total_points INTEGER DEFAULT 0,
        current_streak INTEGER DEFAULT 0,
        longest_streak INTEGER DEFAULT 0,
        last_practice_date DATE
    );

    -- Problem performance tracking (one row per unique multiplication problem)
    CREATE TABLE IF NOT EXISTS problem_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        multiplier_a INTEGER NOT NULL,
        multiplier_b INTEGER NOT NULL,
        times_attempted INTEGER DEFAULT 0,
        times_correct INTEGER DEFAULT 0,
        accuracy_rate REAL DEFAULT 0.0,
        last_attempted TIMESTAMP,
        UNIQUE(multiplier_a, multiplier_b)
    );

    -- Session history
    CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_date DATE NOT NULL,
        problems_attempted INTEGER NOT NULL,
        problems_correct INTEGER NOT NULL,
        points_earned INTEGER NOT NULL,
        session_accuracy REAL NOT NULL,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Individual attempt log (for detailed analysis)
    CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        problem_id INTEGER NOT NULL,
        user_answer INTEGER NOT NULL,
        correct_answer INTEGER NOT NULL,
        is_correct BOOLEAN NOT NULL,
        attempts_needed INTEGER NOT NULL,
        points_awarded INTEGER NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(id),
        FOREIGN KEY (problem_id) REFERENCES problem_stats(id)
    );

    -- Indexes for performance
    CREATE INDEX IF NOT EXISTS idx_problem_stats_accuracy
        ON problem_stats(accuracy_rate);

    CREATE INDEX IF NOT EXISTS idx_problem_stats_lookup
        ON problem_stats(multiplier_a, multiplier_b);

    CREATE INDEX IF NOT EXISTS idx_sessions_date
        ON sessions(session_date);

    CREATE INDEX IF NOT EXISTS idx_attempts_session
        ON attempts(session_id);

    CREATE INDEX IF NOT EXISTS idx_attempts_problem
        ON attempts(problem_id);
    """

    def __init__(self, db_path: Path) -> None:
        """Initialize database manager.

        Args:
            db_path: Path to SQLite database file.
                    Use ":memory:" for in-memory database (testing).
        """
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None

    def initialize(self) -> None:
        """Create database directory and tables if they don't exist."""
        # Create directory for file-based databases
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # Get connection and execute schema
        conn = self.get_connection()
        conn.executescript(self.SCHEMA)
        conn.commit()

    def get_connection(self) -> sqlite3.Connection:
        """Get or create database connection.

        Returns:
            Active SQLite connection with Row factory and foreign keys enabled.
        """
        if self.connection is None:
            # Don't use automatic type detection - handle manually
            self.connection = sqlite3.connect(str(self.db_path))
            # Enable foreign key constraints
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Use Row factory for dict-like access
            self.connection.row_factory = sqlite3.Row

        return self.connection

    def close(self) -> None:
        """Close database connection."""
        if self.connection:
            self.connection.close()
            self.connection = None

    def __enter__(self) -> "Database":
        """Context manager entry."""
        self.initialize()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore
        """Context manager exit."""
        self.close()
