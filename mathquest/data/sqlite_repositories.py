"""SQLite repository implementations.

Concrete implementations of repository protocols using SQLite.
All implementations use parameterized queries to prevent SQL injection.
"""

import sqlite3
from datetime import date, datetime
from typing import List, Optional

from mathquest.config.settings import settings
from mathquest.domain.enums import PerformanceCategory
from mathquest.domain.models import Attempt, Profile, ProblemStats, Session


class SQLiteProfileRepository:
    """SQLite implementation of ProfileRepository."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Initialize repository.

        Args:
            connection: Active SQLite connection.
        """
        self.conn = connection

    def get_profile(self) -> Optional[Profile]:
        """Get the user profile (single user for MVP)."""
        cursor = self.conn.execute(
            """
            SELECT id, name, created_at, total_points, current_streak,
                   longest_streak, last_practice_date
            FROM profile
            LIMIT 1
            """
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return Profile(
            id=row["id"],
            name=row["name"],
            created_at=datetime.fromisoformat(row["created_at"]),
            total_points=row["total_points"],
            current_streak=row["current_streak"],
            longest_streak=row["longest_streak"],
            last_practice_date=(
                date.fromisoformat(row["last_practice_date"])
                if row["last_practice_date"]
                else None
            ),
        )

    def create_profile(self, name: str) -> Profile:
        """Create a new profile."""
        now = datetime.now()
        cursor = self.conn.execute(
            """
            INSERT INTO profile (id, name, created_at, total_points,
                                current_streak, longest_streak, last_practice_date)
            VALUES (1, ?, ?, 0, 0, 0, NULL)
            """,
            (name, now.isoformat()),
        )
        self.conn.commit()

        return Profile(
            id=1,
            name=name,
            created_at=now,
            total_points=0,
            current_streak=0,
            longest_streak=0,
            last_practice_date=None,
        )

    def update_profile(self, profile: Profile) -> None:
        """Update existing profile."""
        self.conn.execute(
            """
            UPDATE profile
            SET name = ?,
                total_points = ?,
                current_streak = ?,
                longest_streak = ?,
                last_practice_date = ?
            WHERE id = ?
            """,
            (
                profile.name,
                profile.total_points,
                profile.current_streak,
                profile.longest_streak,
                (
                    profile.last_practice_date.isoformat()
                    if profile.last_practice_date
                    else None
                ),
                profile.id,
            ),
        )
        self.conn.commit()


class SQLiteProblemStatsRepository:
    """SQLite implementation of ProblemStatsRepository."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Initialize repository.

        Args:
            connection: Active SQLite connection.
        """
        self.conn = connection

    def get_all_problems(self) -> List[ProblemStats]:
        """Get all 200 problem statistics."""
        cursor = self.conn.execute(
            """
            SELECT id, multiplier_a, multiplier_b, times_attempted,
                   times_correct, accuracy_rate, last_attempted
            FROM problem_stats
            ORDER BY multiplier_a, multiplier_b
            """
        )

        problems = []
        for row in cursor.fetchall():
            problems.append(self._row_to_problem_stats(row))

        return problems

    def get_problem(self, a: int, b: int) -> Optional[ProblemStats]:
        """Get statistics for specific problem."""
        cursor = self.conn.execute(
            """
            SELECT id, multiplier_a, multiplier_b, times_attempted,
                   times_correct, accuracy_rate, last_attempted
            FROM problem_stats
            WHERE multiplier_a = ? AND multiplier_b = ?
            """,
            (a, b),
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_problem_stats(row)

    def update_problem(self, stats: ProblemStats) -> None:
        """Update problem statistics."""
        self.conn.execute(
            """
            UPDATE problem_stats
            SET times_attempted = ?,
                times_correct = ?,
                accuracy_rate = ?,
                last_attempted = ?
            WHERE id = ?
            """,
            (
                stats.times_attempted,
                stats.times_correct,
                stats.accuracy_rate,
                (
                    stats.last_attempted.isoformat()
                    if stats.last_attempted
                    else None
                ),
                stats.id,
            ),
        )
        self.conn.commit()

    def get_by_performance(
        self, category: PerformanceCategory
    ) -> List[ProblemStats]:
        """Get problems filtered by performance category."""
        if category == PerformanceCategory.UNATTEMPTED:
            cursor = self.conn.execute(
                """
                SELECT id, multiplier_a, multiplier_b, times_attempted,
                       times_correct, accuracy_rate, last_attempted
                FROM problem_stats
                WHERE times_attempted = 0
                ORDER BY multiplier_a, multiplier_b
                """
            )
        elif category == PerformanceCategory.WEAK:
            cursor = self.conn.execute(
                """
                SELECT id, multiplier_a, multiplier_b, times_attempted,
                       times_correct, accuracy_rate, last_attempted
                FROM problem_stats
                WHERE times_attempted > 0 AND accuracy_rate < ?
                ORDER BY accuracy_rate ASC, multiplier_a, multiplier_b
                """,
                (settings.WEAK_THRESHOLD,),
            )
        elif category == PerformanceCategory.MEDIUM:
            cursor = self.conn.execute(
                """
                SELECT id, multiplier_a, multiplier_b, times_attempted,
                       times_correct, accuracy_rate, last_attempted
                FROM problem_stats
                WHERE times_attempted > 0
                  AND accuracy_rate >= ?
                  AND accuracy_rate < ?
                ORDER BY multiplier_a, multiplier_b
                """,
                (settings.WEAK_THRESHOLD, settings.STRONG_THRESHOLD),
            )
        else:  # STRONG
            cursor = self.conn.execute(
                """
                SELECT id, multiplier_a, multiplier_b, times_attempted,
                       times_correct, accuracy_rate, last_attempted
                FROM problem_stats
                WHERE times_attempted > 0 AND accuracy_rate >= ?
                ORDER BY multiplier_a, multiplier_b
                """,
                (settings.STRONG_THRESHOLD,),
            )

        problems = []
        for row in cursor.fetchall():
            problems.append(self._row_to_problem_stats(row))

        return problems

    def initialize_problems(self) -> None:
        """Initialize all 200 problems (1×1 to 20×10)."""
        # Check if already initialized
        cursor = self.conn.execute("SELECT COUNT(*) as count FROM problem_stats")
        count = cursor.fetchone()["count"]

        if count > 0:
            return  # Already initialized

        # Insert all 200 problems
        problems = []
        for a in range(
            settings.MIN_MULTIPLIER, settings.MAX_MULTIPLIER_A + 1
        ):
            for b in range(
                settings.MIN_MULTIPLIER, settings.MAX_MULTIPLIER_B + 1
            ):
                problems.append((a, b))

        self.conn.executemany(
            """
            INSERT INTO problem_stats
                (multiplier_a, multiplier_b, times_attempted, times_correct,
                 accuracy_rate, last_attempted)
            VALUES (?, ?, 0, 0, 0.0, NULL)
            """,
            problems,
        )
        self.conn.commit()

    def _row_to_problem_stats(self, row: sqlite3.Row) -> ProblemStats:
        """Convert database row to ProblemStats."""
        return ProblemStats(
            id=row["id"],
            multiplier_a=row["multiplier_a"],
            multiplier_b=row["multiplier_b"],
            times_attempted=row["times_attempted"],
            times_correct=row["times_correct"],
            accuracy_rate=row["accuracy_rate"],
            last_attempted=(
                datetime.fromisoformat(row["last_attempted"])
                if row["last_attempted"]
                else None
            ),
        )


class SQLiteSessionRepository:
    """SQLite implementation of SessionRepository."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Initialize repository.

        Args:
            connection: Active SQLite connection.
        """
        self.conn = connection

    def create_session(self, session: Session) -> Session:
        """Create a new session."""
        cursor = self.conn.execute(
            """
            INSERT INTO sessions
                (session_date, problems_attempted, problems_correct,
                 points_earned, session_accuracy, completed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                session.session_date.isoformat(),
                session.problems_attempted,
                session.problems_correct,
                session.points_earned,
                session.session_accuracy,
                session.completed_at.isoformat(),
            ),
        )
        self.conn.commit()

        # Return session with assigned ID
        return Session(
            id=cursor.lastrowid,
            session_date=session.session_date,
            problems_attempted=session.problems_attempted,
            problems_correct=session.problems_correct,
            points_earned=session.points_earned,
            session_accuracy=session.session_accuracy,
            completed_at=session.completed_at,
        )

    def get_recent_sessions(self, limit: int = 10) -> List[Session]:
        """Get most recent sessions."""
        cursor = self.conn.execute(
            """
            SELECT id, session_date, problems_attempted, problems_correct,
                   points_earned, session_accuracy, completed_at
            FROM sessions
            ORDER BY session_date DESC, completed_at DESC
            LIMIT ?
            """,
            (limit,),
        )

        sessions = []
        for row in cursor.fetchall():
            sessions.append(self._row_to_session(row))

        return sessions

    def get_session(self, session_id: int) -> Optional[Session]:
        """Get specific session by ID."""
        cursor = self.conn.execute(
            """
            SELECT id, session_date, problems_attempted, problems_correct,
                   points_earned, session_accuracy, completed_at
            FROM sessions
            WHERE id = ?
            """,
            (session_id,),
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_session(row)

    def get_today_session(self) -> Optional[Session]:
        """Check if session exists for today."""
        today = date.today().isoformat()
        cursor = self.conn.execute(
            """
            SELECT id, session_date, problems_attempted, problems_correct,
                   points_earned, session_accuracy, completed_at
            FROM sessions
            WHERE session_date = ?
            ORDER BY completed_at DESC
            LIMIT 1
            """,
            (today,),
        )
        row = cursor.fetchone()

        if row is None:
            return None

        return self._row_to_session(row)

    def update_session(self, session: Session) -> Session:
        """Update an existing session."""
        self.conn.execute(
            """
            UPDATE sessions
            SET problems_attempted = ?,
                problems_correct = ?,
                points_earned = ?,
                session_accuracy = ?,
                completed_at = ?
            WHERE id = ?
            """,
            (
                session.problems_attempted,
                session.problems_correct,
                session.points_earned,
                session.session_accuracy,
                session.completed_at.isoformat(),
                session.id,
            ),
        )
        self.conn.commit()
        return session

    def _row_to_session(self, row: sqlite3.Row) -> Session:
        """Convert database row to Session."""
        return Session(
            id=row["id"],
            session_date=date.fromisoformat(row["session_date"]),
            problems_attempted=row["problems_attempted"],
            problems_correct=row["problems_correct"],
            points_earned=row["points_earned"],
            session_accuracy=row["session_accuracy"],
            completed_at=datetime.fromisoformat(row["completed_at"]),
        )


class SQLiteAttemptRepository:
    """SQLite implementation of AttemptRepository."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        """Initialize repository.

        Args:
            connection: Active SQLite connection.
        """
        self.conn = connection

    def log_attempt(self, attempt: Attempt) -> Attempt:
        """Log a problem attempt."""
        cursor = self.conn.execute(
            """
            INSERT INTO attempts
                (session_id, problem_id, user_answer, correct_answer,
                 is_correct, attempts_needed, points_awarded, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                attempt.session_id,
                attempt.problem_id,
                attempt.user_answer,
                attempt.correct_answer,
                attempt.is_correct,
                attempt.attempts_needed,
                attempt.points_awarded,
                attempt.timestamp.isoformat(),
            ),
        )
        self.conn.commit()

        # Return attempt with assigned ID
        return Attempt(
            id=cursor.lastrowid,
            session_id=attempt.session_id,
            problem_id=attempt.problem_id,
            user_answer=attempt.user_answer,
            correct_answer=attempt.correct_answer,
            is_correct=attempt.is_correct,
            attempts_needed=attempt.attempts_needed,
            points_awarded=attempt.points_awarded,
            timestamp=attempt.timestamp,
        )

    def get_attempts_for_session(self, session_id: int) -> List[Attempt]:
        """Get all attempts for a session."""
        cursor = self.conn.execute(
            """
            SELECT id, session_id, problem_id, user_answer, correct_answer,
                   is_correct, attempts_needed, points_awarded, timestamp
            FROM attempts
            WHERE session_id = ?
            ORDER BY timestamp ASC
            """,
            (session_id,),
        )

        attempts = []
        for row in cursor.fetchall():
            attempts.append(self._row_to_attempt(row))

        return attempts

    def _row_to_attempt(self, row: sqlite3.Row) -> Attempt:
        """Convert database row to Attempt."""
        return Attempt(
            id=row["id"],
            session_id=row["session_id"],
            problem_id=row["problem_id"],
            user_answer=row["user_answer"],
            correct_answer=row["correct_answer"],
            is_correct=bool(row["is_correct"]),
            attempts_needed=row["attempts_needed"],
            points_awarded=row["points_awarded"],
            timestamp=datetime.fromisoformat(row["timestamp"]),
        )
