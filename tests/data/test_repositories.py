"""Tests for repository implementations."""

from datetime import date, datetime
from pathlib import Path

import pytest

from mathquest.data.database import Database
from mathquest.data.sqlite_repositories import (
    SQLiteAttemptRepository,
    SQLiteProfileRepository,
    SQLiteProblemStatsRepository,
    SQLiteSessionRepository,
)
from mathquest.domain.enums import PerformanceCategory
from mathquest.domain.models import Attempt, Profile, ProblemStats, Session


@pytest.fixture
def in_memory_db():
    """Create an in-memory database for testing."""
    db = Database(Path(":memory:"))
    db.initialize()
    yield db
    db.close()


@pytest.fixture
def profile_repo(in_memory_db):
    """Create ProfileRepository with in-memory database."""
    return SQLiteProfileRepository(in_memory_db.get_connection())


@pytest.fixture
def problem_repo(in_memory_db):
    """Create ProblemStatsRepository with in-memory database."""
    return SQLiteProblemStatsRepository(in_memory_db.get_connection())


@pytest.fixture
def session_repo(in_memory_db):
    """Create SessionRepository with in-memory database."""
    return SQLiteSessionRepository(in_memory_db.get_connection())


@pytest.fixture
def attempt_repo(in_memory_db):
    """Create AttemptRepository with in-memory database."""
    return SQLiteAttemptRepository(in_memory_db.get_connection())


class TestProfileRepository:
    """Tests for ProfileRepository."""

    def test_create_profile(self, profile_repo):
        """Test creating a new profile."""
        profile = profile_repo.create_profile("Alice")

        assert profile.id == 1
        assert profile.name == "Alice"
        assert profile.total_points == 0
        assert profile.current_streak == 0
        assert profile.longest_streak == 0
        assert profile.last_practice_date is None

    def test_get_profile(self, profile_repo):
        """Test retrieving an existing profile."""
        # Create profile
        created = profile_repo.create_profile("Bob")

        # Retrieve profile
        retrieved = profile_repo.get_profile()

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.name == "Bob"

    def test_get_profile_not_exists(self, profile_repo):
        """Test retrieving profile when none exists."""
        profile = profile_repo.get_profile()
        assert profile is None

    def test_update_profile(self, profile_repo):
        """Test updating profile."""
        # Create profile
        profile = profile_repo.create_profile("Charlie")

        # Update profile
        profile.total_points = 100
        profile.current_streak = 5
        profile.longest_streak = 10
        profile.last_practice_date = date.today()
        profile_repo.update_profile(profile)

        # Retrieve updated profile
        updated = profile_repo.get_profile()

        assert updated is not None
        assert updated.total_points == 100
        assert updated.current_streak == 5
        assert updated.longest_streak == 10
        assert updated.last_practice_date == date.today()


class TestProblemStatsRepository:
    """Tests for ProblemStatsRepository."""

    def test_initialize_problems(self, problem_repo):
        """Test initializing all 200 problems."""
        problem_repo.initialize_problems()

        all_problems = problem_repo.get_all_problems()

        # Should have exactly 200 problems (20×10)
        assert len(all_problems) == 200

        # Check range
        multipliers_a = {p.multiplier_a for p in all_problems}
        multipliers_b = {p.multiplier_b for p in all_problems}

        assert multipliers_a == set(range(1, 21))  # 1-20
        assert multipliers_b == set(range(1, 11))  # 1-10

    def test_initialize_problems_idempotent(self, problem_repo):
        """Test that initialize_problems can be called multiple times."""
        problem_repo.initialize_problems()
        problem_repo.initialize_problems()  # Should not duplicate

        all_problems = problem_repo.get_all_problems()
        assert len(all_problems) == 200

    def test_get_problem(self, problem_repo):
        """Test retrieving a specific problem."""
        problem_repo.initialize_problems()

        problem = problem_repo.get_problem(7, 8)

        assert problem is not None
        assert problem.multiplier_a == 7
        assert problem.multiplier_b == 8
        assert problem.correct_answer == 56

    def test_get_problem_not_exists(self, problem_repo):
        """Test retrieving non-existent problem."""
        problem = problem_repo.get_problem(99, 99)
        assert problem is None

    def test_update_problem(self, problem_repo):
        """Test updating problem statistics."""
        problem_repo.initialize_problems()

        # Get a problem
        problem = problem_repo.get_problem(3, 4)
        assert problem is not None

        # Update stats
        problem.times_attempted = 5
        problem.times_correct = 4
        problem.accuracy_rate = 0.8
        problem.last_attempted = datetime.now()

        problem_repo.update_problem(problem)

        # Retrieve and verify
        updated = problem_repo.get_problem(3, 4)

        assert updated is not None
        assert updated.times_attempted == 5
        assert updated.times_correct == 4
        assert updated.accuracy_rate == 0.8
        assert updated.last_attempted is not None

    def test_get_by_performance_unattempted(self, problem_repo):
        """Test filtering unattempted problems."""
        problem_repo.initialize_problems()

        unattempted = problem_repo.get_by_performance(
            PerformanceCategory.UNATTEMPTED
        )

        # All should be unattempted initially
        assert len(unattempted) == 200

    def test_get_by_performance_weak(self, problem_repo):
        """Test filtering weak problems."""
        problem_repo.initialize_problems()

        # Set some problems as weak
        problem1 = problem_repo.get_problem(5, 6)
        assert problem1 is not None
        problem1.times_attempted = 10
        problem1.times_correct = 5
        problem1.accuracy_rate = 0.5  # 50% < 70% threshold
        problem_repo.update_problem(problem1)

        problem2 = problem_repo.get_problem(7, 8)
        assert problem2 is not None
        problem2.times_attempted = 10
        problem2.times_correct = 6
        problem2.accuracy_rate = 0.6  # 60% < 70% threshold
        problem_repo.update_problem(problem2)

        weak = problem_repo.get_by_performance(PerformanceCategory.WEAK)

        assert len(weak) == 2
        assert all(p.accuracy_rate < 0.70 for p in weak)

    def test_get_by_performance_strong(self, problem_repo):
        """Test filtering strong problems."""
        problem_repo.initialize_problems()

        # Set a problem as strong
        problem = problem_repo.get_problem(2, 3)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 9
        problem.accuracy_rate = 0.9  # 90% >= 85% threshold
        problem_repo.update_problem(problem)

        strong = problem_repo.get_by_performance(PerformanceCategory.STRONG)

        assert len(strong) == 1
        assert all(p.accuracy_rate >= 0.85 for p in strong)


class TestSessionRepository:
    """Tests for SessionRepository."""

    def test_create_session(self, session_repo):
        """Test creating a session."""
        session = Session(
            id=0,  # Will be assigned
            session_date=date.today(),
            problems_attempted=12,
            problems_correct=10,
            points_earned=110,
            session_accuracy=0.833,
            completed_at=datetime.now(),
        )

        created = session_repo.create_session(session)

        assert created.id > 0
        assert created.problems_attempted == 12
        assert created.problems_correct == 10
        assert created.points_earned == 110

    def test_get_session(self, session_repo):
        """Test retrieving a specific session."""
        # Create session
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=12,
            problems_correct=11,
            points_earned=115,
            session_accuracy=0.917,
            completed_at=datetime.now(),
        )
        created = session_repo.create_session(session)

        # Retrieve session
        retrieved = session_repo.get_session(created.id)

        assert retrieved is not None
        assert retrieved.id == created.id
        assert retrieved.problems_correct == 11

    def test_get_session_not_exists(self, session_repo):
        """Test retrieving non-existent session."""
        session = session_repo.get_session(999)
        assert session is None

    def test_get_recent_sessions(self, session_repo):
        """Test retrieving recent sessions."""
        # Create multiple sessions
        for i in range(5):
            session = Session(
                id=0,
                session_date=date.today(),
                problems_attempted=12,
                problems_correct=10 + i,
                points_earned=100 + i * 10,
                session_accuracy=0.8,
                completed_at=datetime.now(),
            )
            session_repo.create_session(session)

        # Get recent sessions
        recent = session_repo.get_recent_sessions(limit=3)

        assert len(recent) == 3

    def test_get_today_session(self, session_repo):
        """Test checking for today's session."""
        # No session yet
        assert session_repo.get_today_session() is None

        # Create today's session
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=12,
            problems_correct=10,
            points_earned=110,
            session_accuracy=0.833,
            completed_at=datetime.now(),
        )
        created = session_repo.create_session(session)

        # Should find today's session
        today_session = session_repo.get_today_session()

        assert today_session is not None
        assert today_session.id == created.id


class TestAttemptRepository:
    """Tests for AttemptRepository."""

    def test_log_attempt(self, attempt_repo, session_repo, problem_repo):
        """Test logging an attempt."""
        # Create session and problem first (foreign keys)
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=1,
            problems_correct=1,
            points_earned=10,
            session_accuracy=1.0,
            completed_at=datetime.now(),
        )
        created_session = session_repo.create_session(session)

        # Initialize problems
        problem_repo.initialize_problems()
        problem = problem_repo.get_problem(6, 7)
        assert problem is not None

        attempt = Attempt(
            id=0,  # Will be assigned
            session_id=created_session.id,
            problem_id=problem.id,
            user_answer=42,
            correct_answer=42,
            is_correct=True,
            attempts_needed=1,
            points_awarded=10,
            timestamp=datetime.now(),
        )

        logged = attempt_repo.log_attempt(attempt)

        assert logged.id > 0
        assert logged.user_answer == 42
        assert logged.is_correct is True
        assert logged.points_awarded == 10

    def test_get_attempts_for_session(
        self, attempt_repo, session_repo, problem_repo
    ):
        """Test retrieving attempts for a session."""
        # Create session first
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=3,
            problems_correct=3,
            points_earned=30,
            session_accuracy=1.0,
            completed_at=datetime.now(),
        )
        created_session = session_repo.create_session(session)

        # Initialize problems
        problem_repo.initialize_problems()

        # Log multiple attempts
        for i in range(3):
            problem = problem_repo.get_problem(i + 1, 1)
            assert problem is not None

            attempt = Attempt(
                id=0,
                session_id=created_session.id,
                problem_id=problem.id,
                user_answer=10 + i,
                correct_answer=10 + i,
                is_correct=True,
                attempts_needed=1,
                points_awarded=10,
                timestamp=datetime.now(),
            )
            attempt_repo.log_attempt(attempt)

        # Get attempts for session
        attempts = attempt_repo.get_attempts_for_session(created_session.id)

        assert len(attempts) == 3
        assert all(a.session_id == created_session.id for a in attempts)

    def test_get_attempts_for_session_empty(self, attempt_repo):
        """Test retrieving attempts for non-existent session."""
        attempts = attempt_repo.get_attempts_for_session(999)
        assert len(attempts) == 0
