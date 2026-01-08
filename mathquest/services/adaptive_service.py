"""Adaptive service - Intelligent problem selection."""

import random
from typing import List

from mathquest.config.settings import settings
from mathquest.data.repositories import ProblemStatsRepository
from mathquest.domain.enums import DifficultyLevel, PerformanceCategory
from mathquest.domain.models import ProblemStats


class AdaptiveService:
    """Adaptive problem selection algorithm.

    Selects problems weighted toward weak areas to maximize learning.
    Uses different strategies based on how much data has been collected.
    """

    def __init__(self, problem_repo: ProblemStatsRepository) -> None:
        """Initialize service.

        Args:
            problem_repo: Repository for accessing problem statistics.
        """
        self.problem_repo = problem_repo

    def select_daily_problems(
        self, num_problems: int = None
    ) -> List[ProblemStats]:
        """Select problems weighted toward weak areas.

        Algorithm:
        1. Categorize all problems by performance
        2. If many unattempted (>50): use balanced introduction (50/30/20 by difficulty)
        3. Otherwise: use adaptive selection (50% weak, 30% medium, 20% strong)
        4. Shuffle to avoid pattern recognition

        Args:
            num_problems: Number of problems to select (default from settings).

        Returns:
            List of selected problems.
        """
        if num_problems is None:
            num_problems = settings.PROBLEMS_PER_SESSION

        all_problems = self.problem_repo.get_all_problems()

        # Categorize problems by performance
        categorized = self._categorize_problems(all_problems)

        # Choose selection strategy based on state
        unattempted_count = len(categorized[PerformanceCategory.UNATTEMPTED])

        if unattempted_count > settings.NEW_USER_THRESHOLD:
            # New user - use balanced difficulty distribution
            selected = self._initial_selection(categorized, num_problems)
        else:
            # Experienced user - use adaptive performance-based selection
            selected = self._adaptive_selection(categorized, num_problems)

        # Shuffle to avoid pattern recognition
        random.shuffle(selected)

        return selected[:num_problems]

    def _categorize_problems(
        self, problems: List[ProblemStats]
    ) -> dict[PerformanceCategory, List[ProblemStats]]:
        """Categorize problems by performance.

        Args:
            problems: All problems to categorize.

        Returns:
            Dictionary mapping categories to problem lists.
        """
        categorized: dict[PerformanceCategory, List[ProblemStats]] = {
            PerformanceCategory.WEAK: [],
            PerformanceCategory.MEDIUM: [],
            PerformanceCategory.STRONG: [],
            PerformanceCategory.UNATTEMPTED: [],
        }

        for problem in problems:
            category = self._get_category(problem)
            categorized[category].append(problem)

        return categorized

    def _get_category(self, problem: ProblemStats) -> PerformanceCategory:
        """Get performance category for a problem.

        Args:
            problem: Problem to categorize.

        Returns:
            Performance category based on accuracy rate.
        """
        if problem.times_attempted == 0:
            return PerformanceCategory.UNATTEMPTED
        elif problem.accuracy_rate < settings.WEAK_THRESHOLD:
            return PerformanceCategory.WEAK
        elif problem.accuracy_rate < settings.STRONG_THRESHOLD:
            return PerformanceCategory.MEDIUM
        else:
            return PerformanceCategory.STRONG

    def _initial_selection(
        self,
        categorized: dict[PerformanceCategory, List[ProblemStats]],
        num_problems: int,
    ) -> List[ProblemStats]:
        """Initial balanced selection for new users.

        Distributes problems by difficulty level (50/30/20):
        - 50% from easy (1-10 tables)
        - 30% from medium (11-15 tables)
        - 20% from hard (16-20 tables)

        Args:
            categorized: Problems categorized by performance.
            num_problems: Number of problems to select.

        Returns:
            List of selected problems.
        """
        # Group unattempted problems by difficulty
        unattempted = categorized[PerformanceCategory.UNATTEMPTED]

        easy = [
            p
            for p in unattempted
            if p.difficulty_level == DifficultyLevel.EASY
        ]
        medium = [
            p
            for p in unattempted
            if p.difficulty_level == DifficultyLevel.MEDIUM
        ]
        hard = [
            p
            for p in unattempted
            if p.difficulty_level == DifficultyLevel.HARD
        ]

        # Calculate target counts
        easy_count = int(num_problems * settings.INITIAL_EASY_RATIO)
        medium_count = int(num_problems * settings.INITIAL_MEDIUM_RATIO)
        hard_count = num_problems - easy_count - medium_count

        # Select from each difficulty level
        selected: List[ProblemStats] = []

        if easy:
            selected.extend(random.sample(easy, min(easy_count, len(easy))))
        if medium:
            selected.extend(
                random.sample(medium, min(medium_count, len(medium)))
            )
        if hard:
            selected.extend(random.sample(hard, min(hard_count, len(hard))))

        # Fill remaining slots if needed
        if len(selected) < num_problems:
            # Use any remaining unattempted problems
            remaining = [p for p in unattempted if p not in selected]
            if remaining:
                needed = num_problems - len(selected)
                selected.extend(
                    random.sample(remaining, min(needed, len(remaining)))
                )

        return selected

    def _adaptive_selection(
        self,
        categorized: dict[PerformanceCategory, List[ProblemStats]],
        num_problems: int,
    ) -> List[ProblemStats]:
        """Adaptive selection based on performance.

        Distributes problems by performance category (50/30/20):
        - 50% from weak problems (<70% accuracy)
        - 30% from medium problems (70-85% accuracy)
        - 20% from strong problems (>85% accuracy) + unattempted

        Args:
            categorized: Problems categorized by performance.
            num_problems: Number of problems to select.

        Returns:
            List of selected problems.
        """
        weak = categorized[PerformanceCategory.WEAK]
        medium = categorized[PerformanceCategory.MEDIUM]
        strong = categorized[PerformanceCategory.STRONG]
        unattempted = categorized[PerformanceCategory.UNATTEMPTED]

        # Calculate target counts
        weak_count = min(
            len(weak), int(num_problems * settings.ADAPTIVE_WEAK_RATIO)
        )
        medium_count = min(
            len(medium), int(num_problems * settings.ADAPTIVE_MEDIUM_RATIO)
        )
        strong_count = num_problems - weak_count - medium_count

        # Select from each category
        selected: List[ProblemStats] = []

        if weak:
            selected.extend(random.sample(weak, weak_count))
        if medium:
            selected.extend(random.sample(medium, medium_count))

        # For strong category, combine strong + unattempted
        strong_pool = strong + unattempted
        if strong_pool:
            selected.extend(
                random.sample(strong_pool, min(strong_count, len(strong_pool)))
            )

        # Fill remaining slots if we don't have enough
        if len(selected) < num_problems:
            # Use any available problems not already selected
            all_available = weak + medium + strong + unattempted
            remaining = [p for p in all_available if p not in selected]
            if remaining:
                needed = num_problems - len(selected)
                selected.extend(
                    random.sample(remaining, min(needed, len(remaining)))
                )

        return selected
