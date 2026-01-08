"""Service layer - Business logic and orchestration."""

from pathlib import Path
from typing import Optional

from mathquest.config.settings import settings
from mathquest.data.database import Database
from mathquest.data.sqlite_repositories import (
    SQLiteAttemptRepository,
    SQLiteProfileRepository,
    SQLiteProblemStatsRepository,
    SQLiteSessionRepository,
)
from mathquest.services.adaptive_service import AdaptiveService
from mathquest.services.game_service import GameService
from mathquest.services.hint_service import HintService
from mathquest.services.scoring_service import ScoringService
from mathquest.services.stats_service import StatsService


class ServiceContainer:
    """Dependency injection container.

    Creates and wires all services and repositories.
    Manages database lifecycle.
    """

    def __init__(self, db_path: Optional[Path] = None) -> None:
        """Initialize container with all dependencies.

        Args:
            db_path: Path to database file. If None, uses default from settings.
                    Use ":memory:" for in-memory database (testing).
        """
        # Initialize database
        self.db = Database(db_path or settings.DB_PATH)
        self.db.initialize()
        conn = self.db.get_connection()

        # Initialize repositories
        self.profile_repo = SQLiteProfileRepository(conn)
        self.problem_repo = SQLiteProblemStatsRepository(conn)
        self.session_repo = SQLiteSessionRepository(conn)
        self.attempt_repo = SQLiteAttemptRepository(conn)

        # Initialize all 200 problems if needed
        all_problems = self.problem_repo.get_all_problems()
        if len(all_problems) == 0:
            self.problem_repo.initialize_problems()

        # Initialize services (no database dependencies)
        self.scoring_service = ScoringService()
        self.hint_service = HintService()

        # Initialize services with repository dependencies
        self.adaptive_service = AdaptiveService(self.problem_repo)
        self.stats_service = StatsService(
            self.profile_repo, self.problem_repo, self.session_repo
        )
        self.game_service = GameService(
            self.profile_repo,
            self.problem_repo,
            self.session_repo,
            self.attempt_repo,
            self.adaptive_service,
            self.scoring_service,
            self.hint_service,
        )

    def close(self) -> None:
        """Cleanup resources."""
        self.db.close()

    def __enter__(self) -> "ServiceContainer":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:  # type: ignore
        """Context manager exit."""
        self.close()


# Global container instance (singleton)
_container: Optional[ServiceContainer] = None


def get_container() -> ServiceContainer:
    """Get or create service container (singleton).

    Returns:
        Global ServiceContainer instance.
    """
    global _container
    if _container is None:
        _container = ServiceContainer()
    return _container


def reset_container() -> None:
    """Reset container (useful for testing).

    Closes current container and sets to None.
    """
    global _container
    if _container:
        _container.close()
    _container = None


__all__ = [
    "ServiceContainer",
    "get_container",
    "reset_container",
    "AdaptiveService",
    "GameService",
    "HintService",
    "ScoringService",
    "StatsService",
]
