"""Pytest fixtures for testing."""

from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional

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
from mathquest.services.adaptive_service import AdaptiveService
from mathquest.services.game_service import GameService
from mathquest.services.hint_service import HintService
from mathquest.services.scoring_service import ScoringService
from mathquest.services.stats_service import StatsService


# Database fixtures


@pytest.fixture
def in_memory_db():
    """Create an in-memory database for testing."""
    db = Database(Path(":memory:"))
    db.initialize()
    yield db
    db.close()


# Repository fixtures


@pytest.fixture
def profile_repo(in_memory_db):
    """Create ProfileRepository with in-memory database."""
    return SQLiteProfileRepository(in_memory_db.get_connection())


@pytest.fixture
def problem_repo(in_memory_db):
    """Create ProblemStatsRepository with in-memory database."""
    repo = SQLiteProblemStatsRepository(in_memory_db.get_connection())
    repo.initialize_problems()  # Initialize all 200 problems
    return repo


@pytest.fixture
def session_repo(in_memory_db):
    """Create SessionRepository with in-memory database."""
    return SQLiteSessionRepository(in_memory_db.get_connection())


@pytest.fixture
def attempt_repo(in_memory_db):
    """Create AttemptRepository with in-memory database."""
    return SQLiteAttemptRepository(in_memory_db.get_connection())


# Service fixtures


@pytest.fixture
def scoring_service():
    """Create ScoringService."""
    return ScoringService()


@pytest.fixture
def hint_service():
    """Create HintService."""
    return HintService()


@pytest.fixture
def adaptive_service(problem_repo):
    """Create AdaptiveService with problem repository."""
    return AdaptiveService(problem_repo)


@pytest.fixture
def stats_service(profile_repo, problem_repo, session_repo):
    """Create StatsService with repositories."""
    return StatsService(profile_repo, problem_repo, session_repo)


@pytest.fixture
def game_service(
    profile_repo,
    problem_repo,
    session_repo,
    attempt_repo,
    adaptive_service,
    scoring_service,
    hint_service,
):
    """Create GameService with all dependencies."""
    return GameService(
        profile_repo,
        problem_repo,
        session_repo,
        attempt_repo,
        adaptive_service,
        scoring_service,
        hint_service,
    )


# Helper fixtures


@pytest.fixture
def sample_profile(profile_repo):
    """Create a sample profile for testing."""
    return profile_repo.create_profile("TestUser")


@pytest.fixture
def sample_session(session_repo):
    """Create a sample session for testing."""
    session = Session(
        id=0,
        session_date=date.today(),
        problems_attempted=12,
        problems_correct=10,
        points_earned=110,
        session_accuracy=0.833,
        completed_at=datetime.now(),
    )
    return session_repo.create_session(session)
