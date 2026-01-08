"""Repository protocol definitions (interfaces).

These protocols define the contract for data access without
coupling to any specific implementation. This enables:
- Dependency injection
- Easy testing with in-memory implementations
- Flexibility to swap data sources
"""

from datetime import date
from typing import List, Optional, Protocol

from mathquest.domain.enums import PerformanceCategory
from mathquest.domain.models import Attempt, Profile, ProblemStats, Session


class ProfileRepository(Protocol):
    """Abstract interface for profile storage.

    Single user for MVP, so we don't need list operations.
    """

    def get_profile(self) -> Optional[Profile]:
        """Get the user profile (single user for MVP).

        Returns:
            Profile if exists, None otherwise.
        """
        ...

    def create_profile(self, name: str) -> Profile:
        """Create a new profile.

        Args:
            name: User's name.

        Returns:
            Created profile with ID assigned.
        """
        ...

    def update_profile(self, profile: Profile) -> None:
        """Update existing profile.

        Args:
            profile: Profile to update.
        """
        ...


class ProblemStatsRepository(Protocol):
    """Abstract interface for problem statistics storage."""

    def get_all_problems(self) -> List[ProblemStats]:
        """Get all 200 problem statistics.

        Returns:
            List of all problems (1×1 to 20×10).
        """
        ...

    def get_problem(self, a: int, b: int) -> Optional[ProblemStats]:
        """Get statistics for specific problem.

        Args:
            a: First multiplier (1-20).
            b: Second multiplier (1-10).

        Returns:
            ProblemStats if exists, None otherwise.
        """
        ...

    def update_problem(self, stats: ProblemStats) -> None:
        """Update problem statistics.

        Args:
            stats: Problem statistics to update.
        """
        ...

    def get_by_performance(
        self, category: PerformanceCategory
    ) -> List[ProblemStats]:
        """Get problems filtered by performance category.

        Args:
            category: Performance category to filter by.

        Returns:
            List of problems matching the category.
        """
        ...

    def initialize_problems(self) -> None:
        """Initialize all 200 problems (1×1 to 20×10).

        Creates entries for all problems if they don't exist.
        This should be called once during first-time setup.
        """
        ...


class SessionRepository(Protocol):
    """Abstract interface for session storage."""

    def create_session(self, session: Session) -> Session:
        """Create a new session.

        Args:
            session: Session to create (ID will be assigned).

        Returns:
            Created session with ID assigned.
        """
        ...

    def get_recent_sessions(self, limit: int = 10) -> List[Session]:
        """Get most recent sessions.

        Args:
            limit: Maximum number of sessions to return.

        Returns:
            List of recent sessions, newest first.
        """
        ...

    def get_session(self, session_id: int) -> Optional[Session]:
        """Get specific session by ID.

        Args:
            session_id: Session ID.

        Returns:
            Session if exists, None otherwise.
        """
        ...

    def get_today_session(self) -> Optional[Session]:
        """Check if session exists for today.

        Returns:
            Today's session if exists, None otherwise.
        """
        ...

    def update_session(self, session: Session) -> Session:
        """Update an existing session.

        Args:
            session: Session to update.

        Returns:
            Updated session.
        """
        ...


class AttemptRepository(Protocol):
    """Abstract interface for attempt logging."""

    def log_attempt(self, attempt: Attempt) -> Attempt:
        """Log a problem attempt.

        Args:
            attempt: Attempt to log (ID will be assigned).

        Returns:
            Logged attempt with ID assigned.
        """
        ...

    def get_attempts_for_session(self, session_id: int) -> List[Attempt]:
        """Get all attempts for a session.

        Args:
            session_id: Session ID.

        Returns:
            List of attempts for the session.
        """
        ...
