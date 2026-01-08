"""Domain models for MathQuest."""

from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

from mathquest.domain.enums import DifficultyLevel


@dataclass
class Profile:
    """User profile and progress tracking.

    Attributes:
        id: Unique identifier
        name: User's name
        created_at: When profile was created
        total_points: Cumulative points earned
        current_streak: Current consecutive days streak
        longest_streak: Longest streak ever achieved
        last_practice_date: Date of last completed challenge
    """

    id: int
    name: str
    created_at: datetime
    total_points: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    last_practice_date: Optional[date] = None


@dataclass
class ProblemStats:
    """Statistics for a single multiplication problem.

    Attributes:
        id: Unique identifier
        multiplier_a: First multiplier (1-20)
        multiplier_b: Second multiplier (1-10)
        times_attempted: Total number of attempts
        times_correct: Number of correct answers
        accuracy_rate: Percentage correct (0.0 to 1.0)
        last_attempted: Timestamp of last attempt
    """

    id: int
    multiplier_a: int
    multiplier_b: int
    times_attempted: int = 0
    times_correct: int = 0
    accuracy_rate: float = 0.0
    last_attempted: Optional[datetime] = None

    @property
    def correct_answer(self) -> int:
        """Calculate the correct answer for this problem."""
        return self.multiplier_a * self.multiplier_b

    @property
    def difficulty_level(self) -> DifficultyLevel:
        """Determine difficulty based on multiplier values."""
        max_val = max(self.multiplier_a, self.multiplier_b)
        if max_val <= 10:
            return DifficultyLevel.EASY
        elif max_val <= 15:
            return DifficultyLevel.MEDIUM
        else:
            return DifficultyLevel.HARD


@dataclass
class Session:
    """A single practice session.

    Attributes:
        id: Unique identifier
        session_date: Date of the session
        problems_attempted: Number of problems in session
        problems_correct: Number answered correctly
        points_earned: Points earned in session
        session_accuracy: Accuracy rate for session (0.0 to 1.0)
        completed_at: Timestamp when session completed
    """

    id: int
    session_date: date
    problems_attempted: int
    problems_correct: int
    points_earned: int
    session_accuracy: float
    completed_at: datetime


@dataclass
class Attempt:
    """A single attempt at solving a problem.

    Attributes:
        id: Unique identifier
        session_id: Reference to parent session
        problem_id: Reference to problem attempted
        user_answer: Answer provided by user
        correct_answer: The correct answer
        is_correct: Whether answer was correct
        attempts_needed: Number of attempts before correct/giving up
        points_awarded: Points awarded for this attempt
        timestamp: When the attempt was made
    """

    id: int
    session_id: int
    problem_id: int
    user_answer: int
    correct_answer: int
    is_correct: bool
    attempts_needed: int
    points_awarded: int
    timestamp: datetime
