"""Tests for AdaptiveService."""

from mathquest.domain.enums import DifficultyLevel, PerformanceCategory


class TestAdaptiveService:
    """Tests for AdaptiveService."""

    def test_select_daily_problems_count(self, adaptive_service):
        """Test that correct number of problems are selected."""
        problems = adaptive_service.select_daily_problems(12)

        assert len(problems) == 12

    def test_select_daily_problems_no_duplicates(self, adaptive_service):
        """Test that selected problems are unique."""
        problems = adaptive_service.select_daily_problems(12)

        # Check for duplicates
        problem_ids = [p.id for p in problems]
        assert len(problem_ids) == len(set(problem_ids))

    def test_select_initial_distribution(
        self, adaptive_service, problem_repo
    ):
        """Test initial distribution for new users."""
        # All problems are unattempted initially
        problems = adaptive_service.select_daily_problems(12)

        # Count by difficulty level
        easy = sum(
            1 for p in problems if p.difficulty_level == DifficultyLevel.EASY
        )
        medium = sum(
            1 for p in problems if p.difficulty_level == DifficultyLevel.MEDIUM
        )
        hard = sum(
            1 for p in problems if p.difficulty_level == DifficultyLevel.HARD
        )

        # Should roughly follow 50/30/20 distribution
        assert 4 <= easy <= 8  # Approximately 50%
        assert 2 <= medium <= 5  # Approximately 30%
        assert 1 <= hard <= 4  # Approximately 20%

    def test_select_adaptive_with_weak_problems(
        self, adaptive_service, problem_repo
    ):
        """Test adaptive selection prioritizes weak problems."""
        # Mark some problems as weak
        weak_problem1 = problem_repo.get_problem(5, 6)
        assert weak_problem1 is not None
        weak_problem1.times_attempted = 10
        weak_problem1.times_correct = 5
        weak_problem1.accuracy_rate = 0.5
        problem_repo.update_problem(weak_problem1)

        weak_problem2 = problem_repo.get_problem(7, 8)
        assert weak_problem2 is not None
        weak_problem2.times_attempted = 10
        weak_problem2.times_correct = 6
        weak_problem2.accuracy_rate = 0.6
        problem_repo.update_problem(weak_problem2)

        # Mark many problems as strong to trigger adaptive mode
        for i in range(3, 20):
            for j in range(1, 11):
                if i == 5 and j == 6:
                    continue  # Skip weak problem
                if i == 7 and j == 8:
                    continue  # Skip weak problem

                problem = problem_repo.get_problem(i, j)
                if problem:
                    problem.times_attempted = 10
                    problem.times_correct = 9
                    problem.accuracy_rate = 0.9
                    problem_repo.update_problem(problem)

        # Run selection multiple times to verify weighting
        weak_appearances = 0
        for _ in range(10):
            problems = adaptive_service.select_daily_problems(12)
            problem_ids = {p.id for p in problems}
            if weak_problem1.id in problem_ids or weak_problem2.id in problem_ids:
                weak_appearances += 1

        # Weak problems should appear frequently (probabilistic test)
        assert weak_appearances >= 7

    def test_categorize_problem_unattempted(self, adaptive_service):
        """Test categorizing unattempted problem."""
        from mathquest.domain.models import ProblemStats

        problem = ProblemStats(
            id=1, multiplier_a=5, multiplier_b=6, times_attempted=0
        )

        category = adaptive_service._get_category(problem)

        assert category == PerformanceCategory.UNATTEMPTED

    def test_categorize_problem_weak(self, adaptive_service):
        """Test categorizing weak problem."""
        from mathquest.domain.models import ProblemStats

        problem = ProblemStats(
            id=1,
            multiplier_a=5,
            multiplier_b=6,
            times_attempted=10,
            times_correct=5,
            accuracy_rate=0.5,
        )

        category = adaptive_service._get_category(problem)

        assert category == PerformanceCategory.WEAK

    def test_categorize_problem_medium(self, adaptive_service):
        """Test categorizing medium problem."""
        from mathquest.domain.models import ProblemStats

        problem = ProblemStats(
            id=1,
            multiplier_a=5,
            multiplier_b=6,
            times_attempted=10,
            times_correct=8,
            accuracy_rate=0.8,
        )

        category = adaptive_service._get_category(problem)

        assert category == PerformanceCategory.MEDIUM

    def test_categorize_problem_strong(self, adaptive_service):
        """Test categorizing strong problem."""
        from mathquest.domain.models import ProblemStats

        problem = ProblemStats(
            id=1,
            multiplier_a=5,
            multiplier_b=6,
            times_attempted=10,
            times_correct=9,
            accuracy_rate=0.9,
        )

        category = adaptive_service._get_category(problem)

        assert category == PerformanceCategory.STRONG
