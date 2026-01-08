"""Stats service - Statistics calculation and formatting."""

from datetime import date, timedelta
from typing import List, Optional

from mathquest.config.settings import settings
from mathquest.data.repositories import (
    ProfileRepository,
    ProblemStatsRepository,
    SessionRepository,
)
from mathquest.domain.models import ProblemStats, Session


class StatsService:
    """Calculate and format statistics.

    Provides various statistical views of user progress:
    - Overall performance summary
    - Weak areas identification
    - Mastery tracking
    - Recent improvement trends
    """

    def __init__(
        self,
        profile_repo: ProfileRepository,
        problem_repo: ProblemStatsRepository,
        session_repo: SessionRepository,
    ) -> None:
        """Initialize service.

        Args:
            profile_repo: Repository for profile data.
            problem_repo: Repository for problem statistics.
            session_repo: Repository for session history.
        """
        self.profile_repo = profile_repo
        self.problem_repo = problem_repo
        self.session_repo = session_repo

    def get_overview_stats(self) -> dict:
        """Get overall performance summary.

        Returns:
            Dictionary with overview statistics:
            - total_solved: Total problems attempted
            - accuracy: Overall accuracy percentage (0-100)
            - total_points: Cumulative points
            - current_streak: Current consecutive days
            - longest_streak: Longest streak achieved
        """
        profile = self.profile_repo.get_profile()
        all_problems = self.problem_repo.get_all_problems()

        # Calculate total attempted and accuracy
        attempted_problems = [
            p for p in all_problems if p.times_attempted > 0
        ]
        total_attempted = sum(p.times_attempted for p in attempted_problems)
        total_correct = sum(p.times_correct for p in attempted_problems)

        accuracy = (
            (total_correct / total_attempted * 100) if total_attempted > 0 else 0
        )

        return {
            "total_solved": total_attempted,
            "accuracy": accuracy,
            "total_points": profile.total_points if profile else 0,
            "current_streak": profile.current_streak if profile else 0,
            "longest_streak": profile.longest_streak if profile else 0,
        }

    def get_weak_areas(self, limit: int = None) -> List[ProblemStats]:
        """Get problems with <70% accuracy.

        Args:
            limit: Maximum number of weak areas to return.

        Returns:
            List of problem stats sorted by accuracy (worst first).
        """
        if limit is None:
            limit = settings.WEAK_AREAS_LIMIT

        all_problems = self.problem_repo.get_all_problems()

        # Filter for weak problems (attempted and <70% accuracy)
        weak_problems = [
            p
            for p in all_problems
            if p.times_attempted > 0 and p.accuracy_rate < settings.WEAK_THRESHOLD
        ]

        # Sort by accuracy (worst first)
        weak_problems.sort(key=lambda p: p.accuracy_rate)

        return weak_problems[:limit]

    def get_mastered_count(self) -> int:
        """Get count of problems with >90% accuracy.

        Returns:
            Number of mastered problems.
        """
        all_problems = self.problem_repo.get_all_problems()

        mastered = [
            p
            for p in all_problems
            if p.times_attempted > 0
            and p.accuracy_rate >= settings.MASTERY_THRESHOLD
        ]

        return len(mastered)

    def get_recent_sessions(self, limit: int = None) -> List[Session]:
        """Get recent session history.

        Args:
            limit: Maximum number of sessions to return.

        Returns:
            List of recent sessions, newest first.
        """
        if limit is None:
            limit = settings.DEFAULT_RECENT_SESSIONS

        return self.session_repo.get_recent_sessions(limit=limit)

    def calculate_recent_improvement(self, days: int = 7) -> Optional[float]:
        """Calculate improvement over recent period.

        Compares average accuracy in recent days vs overall accuracy.

        Args:
            days: Number of recent days to consider.

        Returns:
            Improvement percentage (positive = improvement, negative = decline).
            None if not enough data.
        """
        cutoff_date = date.today() - timedelta(days=days)

        # Get all sessions
        all_sessions = self.session_repo.get_recent_sessions(limit=100)

        if len(all_sessions) < 2:
            return None

        # Split into recent and historical
        recent_sessions = [
            s for s in all_sessions if s.session_date >= cutoff_date
        ]
        historical_sessions = [
            s for s in all_sessions if s.session_date < cutoff_date
        ]

        if not recent_sessions or not historical_sessions:
            return None

        # Calculate average accuracy for each period
        recent_accuracy = sum(s.session_accuracy for s in recent_sessions) / len(
            recent_sessions
        )
        historical_accuracy = sum(
            s.session_accuracy for s in historical_sessions
        ) / len(historical_sessions)

        # Calculate improvement (as percentage points)
        improvement = (recent_accuracy - historical_accuracy) * 100

        return improvement

    def get_problem_distribution(self) -> dict:
        """Get distribution of problems by performance category.

        Returns:
            Dictionary with counts for each category:
            - unattempted: Not yet tried
            - weak: <70% accuracy
            - medium: 70-85% accuracy
            - strong: >85% accuracy
            - mastered: >90% accuracy
        """
        all_problems = self.problem_repo.get_all_problems()

        unattempted = sum(1 for p in all_problems if p.times_attempted == 0)
        weak = sum(
            1
            for p in all_problems
            if p.times_attempted > 0 and p.accuracy_rate < settings.WEAK_THRESHOLD
        )
        medium = sum(
            1
            for p in all_problems
            if p.times_attempted > 0
            and settings.WEAK_THRESHOLD <= p.accuracy_rate < settings.STRONG_THRESHOLD
        )
        strong = sum(
            1
            for p in all_problems
            if p.times_attempted > 0
            and settings.STRONG_THRESHOLD <= p.accuracy_rate < settings.MASTERY_THRESHOLD
        )
        mastered = sum(
            1
            for p in all_problems
            if p.times_attempted > 0
            and p.accuracy_rate >= settings.MASTERY_THRESHOLD
        )

        return {
            "unattempted": unattempted,
            "weak": weak,
            "medium": medium,
            "strong": strong,
            "mastered": mastered,
        }
