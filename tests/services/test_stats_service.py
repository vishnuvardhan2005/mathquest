"""Tests for StatsService."""

from datetime import date, datetime, timedelta

import pytest


class TestStatsService:
    """Tests for StatsService."""

    def test_get_overview_stats_no_profile(self, stats_service):
        """Test overview stats when no profile exists."""
        stats = stats_service.get_overview_stats()

        assert stats["total_solved"] == 0
        assert stats["accuracy"] == 0
        assert stats["total_points"] == 0
        assert stats["current_streak"] == 0
        assert stats["longest_streak"] == 0

    def test_get_overview_stats_with_profile(
        self, stats_service, sample_profile, problem_repo, profile_repo
    ):
        """Test overview stats with profile and problems."""
        # Update profile and save
        sample_profile.total_points = 100
        sample_profile.current_streak = 5
        sample_profile.longest_streak = 10
        profile_repo.update_profile(sample_profile)

        # Mark some problems as attempted
        problem = problem_repo.get_problem(3, 4)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 8
        problem.accuracy_rate = 0.8
        problem_repo.update_problem(problem)

        problem2 = problem_repo.get_problem(5, 6)
        assert problem2 is not None
        problem2.times_attempted = 5
        problem2.times_correct = 5
        problem2.accuracy_rate = 1.0
        problem_repo.update_problem(problem2)

        stats = stats_service.get_overview_stats()

        assert stats["total_solved"] == 15  # 10 + 5
        assert stats["accuracy"] == pytest.approx(86.67, rel=0.1)  # 13/15
        assert stats["total_points"] == 100

    def test_get_weak_areas_none(self, stats_service):
        """Test weak areas when all unattempted."""
        weak = stats_service.get_weak_areas()

        assert len(weak) == 0

    def test_get_weak_areas_with_weak_problems(
        self, stats_service, problem_repo
    ):
        """Test weak areas identification."""
        # Create weak problems
        problem1 = problem_repo.get_problem(7, 8)
        assert problem1 is not None
        problem1.times_attempted = 10
        problem1.times_correct = 5
        problem1.accuracy_rate = 0.5
        problem_repo.update_problem(problem1)

        problem2 = problem_repo.get_problem(9, 10)
        assert problem2 is not None
        problem2.times_attempted = 10
        problem2.times_correct = 6
        problem2.accuracy_rate = 0.6
        problem_repo.update_problem(problem2)

        weak = stats_service.get_weak_areas()

        assert len(weak) == 2
        # Should be sorted by accuracy (worst first)
        assert weak[0].accuracy_rate < weak[1].accuracy_rate

    def test_get_weak_areas_limit(self, stats_service, problem_repo):
        """Test weak areas with limit."""
        # Create multiple weak problems
        for i in range(5):
            problem = problem_repo.get_problem(i + 1, 1)
            assert problem is not None
            problem.times_attempted = 10
            problem.times_correct = 3
            problem.accuracy_rate = 0.3
            problem_repo.update_problem(problem)

        weak = stats_service.get_weak_areas(limit=3)

        assert len(weak) == 3

    def test_get_mastered_count_none(self, stats_service):
        """Test mastered count when nothing mastered."""
        count = stats_service.get_mastered_count()

        assert count == 0

    def test_get_mastered_count_with_mastered(
        self, stats_service, problem_repo
    ):
        """Test mastered count."""
        # Create mastered problems (>90% accuracy)
        for i in range(5):
            problem = problem_repo.get_problem(i + 1, 1)
            assert problem is not None
            problem.times_attempted = 10
            problem.times_correct = 10
            problem.accuracy_rate = 1.0
            problem_repo.update_problem(problem)

        count = stats_service.get_mastered_count()

        assert count == 5

    def test_get_recent_sessions_empty(self, stats_service):
        """Test recent sessions when none exist."""
        sessions = stats_service.get_recent_sessions()

        assert len(sessions) == 0

    def test_get_recent_sessions_with_data(
        self, stats_service, session_repo
    ):
        """Test recent sessions."""
        from mathquest.domain.models import Session

        # Create sessions
        for i in range(5):
            session = Session(
                id=0,
                session_date=date.today() - timedelta(days=i),
                problems_attempted=12,
                problems_correct=10,
                points_earned=110,
                session_accuracy=0.833,
                completed_at=datetime.now(),
            )
            session_repo.create_session(session)

        sessions = stats_service.get_recent_sessions(limit=3)

        assert len(sessions) == 3

    def test_get_problem_distribution_all_unattempted(
        self, stats_service
    ):
        """Test problem distribution for new user."""
        dist = stats_service.get_problem_distribution()

        assert dist["unattempted"] == 200
        assert dist["weak"] == 0
        assert dist["medium"] == 0
        assert dist["strong"] == 0
        assert dist["mastered"] == 0

    def test_get_problem_distribution_mixed(
        self, stats_service, problem_repo
    ):
        """Test problem distribution with mixed performance."""
        # Create weak problem
        problem = problem_repo.get_problem(1, 1)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 5
        problem.accuracy_rate = 0.5
        problem_repo.update_problem(problem)

        # Create medium problem
        problem = problem_repo.get_problem(2, 2)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 8
        problem.accuracy_rate = 0.8
        problem_repo.update_problem(problem)

        # Create strong problem (85-90%)
        problem = problem_repo.get_problem(3, 3)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 9
        problem.accuracy_rate = 0.87  # Between 0.85 and 0.90
        problem_repo.update_problem(problem)

        # Create mastered problem (>=90%)
        problem = problem_repo.get_problem(4, 4)
        assert problem is not None
        problem.times_attempted = 10
        problem.times_correct = 10
        problem.accuracy_rate = 1.0
        problem_repo.update_problem(problem)

        dist = stats_service.get_problem_distribution()

        assert dist["unattempted"] == 196
        assert dist["weak"] == 1
        assert dist["medium"] == 1
        assert dist["strong"] == 1
        assert dist["mastered"] == 1
