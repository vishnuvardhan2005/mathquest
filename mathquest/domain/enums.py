"""Domain enumerations for MathQuest."""

from enum import Enum


class DifficultyLevel(Enum):
    """Problem difficulty based on multiplier values."""

    EASY = "easy"  # 1-10 tables
    MEDIUM = "medium"  # 11-15 tables
    HARD = "hard"  # 16-20 tables


class PerformanceCategory(Enum):
    """Performance category based on accuracy rate."""

    WEAK = "weak"  # <70% accuracy
    MEDIUM = "medium"  # 70-85% accuracy
    STRONG = "strong"  # >85% accuracy
    UNATTEMPTED = "unattempted"  # Not yet attempted
