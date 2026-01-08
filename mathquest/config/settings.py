"""Application configuration and constants."""

from pathlib import Path
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Application configuration (immutable).

    All settings are defined as class attributes with sensible defaults.
    The frozen=True ensures immutability.
    """

    # Database configuration
    DB_DIR: Path = Path.home() / ".mathquest"
    DB_PATH: Path = DB_DIR / "mathquest.db"

    # Game settings
    PROBLEMS_PER_SESSION: int = 12
    MAX_ATTEMPTS: int = 3

    # Problem range (1×1 to 20×10 = 200 problems)
    MIN_MULTIPLIER: int = 1
    MAX_MULTIPLIER_A: int = 20  # First multiplier (rows)
    MAX_MULTIPLIER_B: int = 10  # Second multiplier (columns)

    # Scoring system
    POINTS_FIRST_ATTEMPT: int = 10
    POINTS_SECOND_ATTEMPT: int = 5
    POINTS_THIRD_ATTEMPT: int = 2

    # Performance thresholds for categorization
    WEAK_THRESHOLD: float = 0.70  # Below this is "weak"
    STRONG_THRESHOLD: float = 0.85  # Above this is "strong"
    MASTERY_THRESHOLD: float = 0.90  # Above this is "mastered"

    # Adaptive algorithm ratios (must sum to ~1.0)
    ADAPTIVE_WEAK_RATIO: float = 0.50  # 50% from weak problems
    ADAPTIVE_MEDIUM_RATIO: float = 0.30  # 30% from medium problems
    ADAPTIVE_STRONG_RATIO: float = 0.20  # 20% from strong problems

    # Initial distribution before enough data is collected
    # Based on difficulty level (easy/medium/hard)
    INITIAL_EASY_RATIO: float = 0.50  # 50% from 1-10 tables
    INITIAL_MEDIUM_RATIO: float = 0.30  # 30% from 11-15 tables
    INITIAL_HARD_RATIO: float = 0.20  # 20% from 16-20 tables

    # Threshold for considering user as "new" (unattempted problems)
    NEW_USER_THRESHOLD: int = 50  # If >50 unattempted, use initial distribution

    # Hint generation settings
    MAX_EXPLICIT_ADDITION: int = 10  # Max multiplier to show full addition

    # Statistics settings
    DEFAULT_RECENT_SESSIONS: int = 10  # Number of recent sessions to show
    WEAK_AREAS_LIMIT: int = 10  # Max weak areas to display


# Global settings instance (singleton)
settings = Settings()
