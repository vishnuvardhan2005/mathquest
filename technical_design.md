# MathQuest - Technical Design Document

**Version:** 1.0
**Date:** 2026-01-07
**Status:** Approved for Implementation

---

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [System Architecture](#system-architecture)
3. [Project Structure](#project-structure)
4. [Layer Specifications](#layer-specifications)
5. [Dependency Injection](#dependency-injection)
6. [Testing Strategy](#testing-strategy)
7. [Technology Stack](#technology-stack)
8. [Implementation Phases](#implementation-phases)
9. [Design Patterns](#design-patterns)
10. [Key Design Decisions](#key-design-decisions)

---

## Architecture Overview

### Architectural Style
**Layered Architecture** with strict separation of concerns:
- **Presentation Layer** (CLI) → **Service Layer** (Business Logic) → **Data Layer** (Persistence) → **Domain Layer** (Entities)

### Core Principles
1. **Modularity**: Clear boundaries between database, business logic, and UI
2. **Type Safety**: Full Python type hints for static analysis
3. **Testability**: Protocol-based Dependency Injection for unit testing
4. **SOLID Principles**: Single responsibility, open/closed, interface segregation

### Design Philosophy
- **Clean Architecture**: Dependencies flow inward toward domain
- **Dependency Inversion**: High-level modules don't depend on low-level modules
- **Protocol-based Abstractions**: Enable testing without concrete implementations
- **Domain-Driven Design**: Rich domain models with business logic

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Presentation Layer                        │
│  ┌───────────────────────────────────────────────────────┐  │
│  │    CLI (Click + Rich)                                  │  │
│  │  • Commands (start, stats, reset)                     │  │
│  │  • UI Components (formatters, prompts)                │  │
│  │  • Console (Rich singleton)                           │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      Service Layer                           │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Business Logic Services                              │  │
│  │  • GameService (orchestration)                        │  │
│  │  • AdaptiveService (problem selection)               │  │
│  │  • ScoringService (points & streaks)                 │  │
│  │  • HintService (hint generation)                     │  │
│  │  • StatsService (statistics)                         │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                       Data Layer                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Repository Pattern (Protocol-based)                  │  │
│  │  • ProfileRepository                                  │  │
│  │  • ProblemStatsRepository                            │  │
│  │  • SessionRepository                                 │  │
│  │  • AttemptRepository                                 │  │
│  │                                                       │  │
│  │  SQLite Implementations                              │  │
│  │  • Database (connection, schema)                     │  │
│  │  • SQLite*Repository (concrete implementations)      │  │
│  └───────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                      Domain Layer                            │
│  ┌───────────────────────────────────────────────────────┐  │
│  │  Pure Business Entities (Dataclasses)                 │  │
│  │  • Profile                                            │  │
│  │  • ProblemStats                                       │  │
│  │  • Session                                            │  │
│  │  • Attempt                                            │  │
│  │  • Enums (DifficultyLevel, PerformanceCategory)      │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```
mathquest/
├── mathquest/                      # Main application package
│   ├── __init__.py                # Package init, version
│   │
│   ├── domain/                    # Domain models (pure Python)
│   │   ├── __init__.py
│   │   ├── models.py              # Profile, ProblemStats, Session, Attempt
│   │   └── enums.py               # DifficultyLevel, PerformanceCategory
│   │
│   ├── data/                      # Data access layer
│   │   ├── __init__.py
│   │   ├── database.py            # DB connection, schema management
│   │   ├── repositories.py        # Repository protocols (interfaces)
│   │   └── sqlite_repositories.py # SQLite concrete implementations
│   │
│   ├── services/                  # Business logic layer
│   │   ├── __init__.py            # ServiceContainer (DI)
│   │   ├── game_service.py        # Daily challenge orchestration
│   │   ├── adaptive_service.py    # Adaptive problem selection
│   │   ├── scoring_service.py     # Points & streaks calculation
│   │   ├── hint_service.py        # Educational hint generation
│   │   └── stats_service.py       # Statistics calculation
│   │
│   ├── cli/                       # Presentation layer
│   │   ├── __init__.py
│   │   ├── app.py                 # Click CLI application
│   │   ├── commands/              # Command implementations
│   │   │   ├── __init__.py
│   │   │   ├── start.py           # Start daily challenge
│   │   │   ├── stats.py           # Display statistics
│   │   │   └── reset.py           # Reset progress
│   │   └── ui/                    # Rich UI components
│   │       ├── __init__.py
│   │       ├── console.py         # Rich console singleton
│   │       ├── formatters.py      # Display formatters
│   │       └── prompts.py         # Input prompts
│   │
│   ├── config/                    # Configuration
│   │   ├── __init__.py
│   │   └── settings.py            # Application settings
│   │
│   └── utils/                     # Utilities
│       ├── __init__.py
│       └── date_utils.py          # Date/time helpers
│
├── tests/                         # Test suite
│   ├── __init__.py
│   ├── conftest.py                # Pytest fixtures
│   ├── domain/
│   │   └── test_models.py
│   ├── services/
│   │   ├── test_adaptive_service.py
│   │   ├── test_scoring_service.py
│   │   ├── test_hint_service.py
│   │   ├── test_stats_service.py
│   │   └── test_game_service.py
│   ├── data/
│   │   └── test_repositories.py
│   └── integration/
│       └── test_full_session.py
│
├── spec.md                        # Product specification
├── technical_design.md            # This document
├── README.md                      # User documentation
├── requirements.txt               # Production dependencies
├── requirements-dev.txt           # Development dependencies
├── pyproject.toml                 # Project metadata, tool config
├── setup.py                       # Package setup
└── .gitignore                     # Git ignore rules
```

---

## Layer Specifications

### 1. Domain Layer (`mathquest/domain/`)

**Purpose**: Pure business entities with no external dependencies

**Characteristics**:
- Dataclasses with type hints
- No I/O operations
- No framework dependencies
- Business logic as properties/methods
- Immutable where possible

#### Domain Models

##### `models.py`
```python
from dataclasses import dataclass
from datetime import datetime, date
from typing import Optional

@dataclass
class Profile:
    """User profile and progress"""
    id: int
    name: str
    created_at: datetime
    total_points: int = 0
    current_streak: int = 0
    longest_streak: int = 0
    last_practice_date: Optional[date] = None

@dataclass
class ProblemStats:
    """Statistics for a single multiplication problem"""
    id: int
    multiplier_a: int
    multiplier_b: int
    times_attempted: int = 0
    times_correct: int = 0
    accuracy_rate: float = 0.0
    last_attempted: Optional[datetime] = None

    @property
    def correct_answer(self) -> int:
        """Calculate the correct answer"""
        return self.multiplier_a * self.multiplier_b

    @property
    def difficulty_level(self) -> DifficultyLevel:
        """Determine difficulty based on multipliers"""
        max_val = max(self.multiplier_a, self.multiplier_b)
        if max_val <= 10:
            return DifficultyLevel.EASY
        elif max_val <= 15:
            return DifficultyLevel.MEDIUM
        else:
            return DifficultyLevel.HARD

@dataclass
class Session:
    """A single practice session"""
    id: int
    session_date: date
    problems_attempted: int
    problems_correct: int
    points_earned: int
    session_accuracy: float
    completed_at: datetime

@dataclass
class Attempt:
    """A single attempt at a problem"""
    id: int
    session_id: int
    problem_id: int
    user_answer: int
    correct_answer: int
    is_correct: bool
    attempts_needed: int
    points_awarded: int
    timestamp: datetime
```

##### `enums.py`
```python
from enum import Enum

class DifficultyLevel(Enum):
    """Problem difficulty based on multiplier values"""
    EASY = "easy"           # 1-10 tables
    MEDIUM = "medium"       # 11-15 tables
    HARD = "hard"           # 16-20 tables

class PerformanceCategory(Enum):
    """Performance category based on accuracy"""
    WEAK = "weak"           # <70% accuracy
    MEDIUM = "medium"       # 70-85% accuracy
    STRONG = "strong"       # >85% accuracy
    UNATTEMPTED = "unattempted"
```

---

### 2. Data Layer (`mathquest/data/`)

**Purpose**: Data persistence with abstraction for testability

**Characteristics**:
- Protocol-based interfaces (not ABCs)
- SQLite concrete implementations
- Transaction management
- Connection pooling
- Schema migrations

#### Repository Protocols

##### `repositories.py`
```python
from typing import Protocol, Optional, List
from datetime import date
from mathquest.domain.models import Profile, ProblemStats, Session, Attempt
from mathquest.domain.enums import PerformanceCategory

class ProfileRepository(Protocol):
    """Abstract interface for profile storage"""

    def get_profile(self) -> Optional[Profile]:
        """Get the user profile (single user for MVP)"""
        ...

    def create_profile(self, name: str) -> Profile:
        """Create a new profile"""
        ...

    def update_profile(self, profile: Profile) -> None:
        """Update existing profile"""
        ...

class ProblemStatsRepository(Protocol):
    """Abstract interface for problem statistics storage"""

    def get_all_problems(self) -> List[ProblemStats]:
        """Get all 200 problem statistics"""
        ...

    def get_problem(self, a: int, b: int) -> Optional[ProblemStats]:
        """Get statistics for specific problem"""
        ...

    def update_problem(self, stats: ProblemStats) -> None:
        """Update problem statistics"""
        ...

    def get_by_performance(
        self,
        category: PerformanceCategory
    ) -> List[ProblemStats]:
        """Get problems filtered by performance category"""
        ...

    def initialize_problems(self) -> None:
        """Initialize all 200 problems (1×1 to 20×10)"""
        ...

class SessionRepository(Protocol):
    """Abstract interface for session storage"""

    def create_session(self, session: Session) -> Session:
        """Create a new session"""
        ...

    def get_recent_sessions(self, limit: int = 10) -> List[Session]:
        """Get most recent sessions"""
        ...

    def get_session(self, session_id: int) -> Optional[Session]:
        """Get specific session by ID"""
        ...

    def get_today_session(self) -> Optional[Session]:
        """Check if session exists for today"""
        ...

class AttemptRepository(Protocol):
    """Abstract interface for attempt logging"""

    def log_attempt(self, attempt: Attempt) -> Attempt:
        """Log a problem attempt"""
        ...

    def get_attempts_for_session(
        self,
        session_id: int
    ) -> List[Attempt]:
        """Get all attempts for a session"""
        ...
```

#### Database Schema

##### `database.py`
```python
from pathlib import Path
from typing import Optional
import sqlite3

class Database:
    """Database connection and schema management"""

    SCHEMA = """
    -- User profile (single user for MVP)
    CREATE TABLE IF NOT EXISTS profile (
        id INTEGER PRIMARY KEY,
        name TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        total_points INTEGER DEFAULT 0,
        current_streak INTEGER DEFAULT 0,
        longest_streak INTEGER DEFAULT 0,
        last_practice_date DATE
    );

    -- Problem performance tracking
    CREATE TABLE IF NOT EXISTS problem_stats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        multiplier_a INTEGER NOT NULL,
        multiplier_b INTEGER NOT NULL,
        times_attempted INTEGER DEFAULT 0,
        times_correct INTEGER DEFAULT 0,
        accuracy_rate REAL DEFAULT 0.0,
        last_attempted TIMESTAMP,
        UNIQUE(multiplier_a, multiplier_b)
    );

    -- Session history
    CREATE TABLE IF NOT EXISTS sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_date DATE NOT NULL,
        problems_attempted INTEGER NOT NULL,
        problems_correct INTEGER NOT NULL,
        points_earned INTEGER NOT NULL,
        session_accuracy REAL NOT NULL,
        completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Individual attempt log
    CREATE TABLE IF NOT EXISTS attempts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        problem_id INTEGER NOT NULL,
        user_answer INTEGER NOT NULL,
        correct_answer INTEGER NOT NULL,
        is_correct BOOLEAN NOT NULL,
        attempts_needed INTEGER NOT NULL,
        points_awarded INTEGER NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (session_id) REFERENCES sessions(id),
        FOREIGN KEY (problem_id) REFERENCES problem_stats(id)
    );

    -- Indexes for performance
    CREATE INDEX IF NOT EXISTS idx_problem_stats_accuracy
        ON problem_stats(accuracy_rate);
    CREATE INDEX IF NOT EXISTS idx_sessions_date
        ON sessions(session_date);
    CREATE INDEX IF NOT EXISTS idx_attempts_session
        ON attempts(session_id);
    """

    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.connection: Optional[sqlite3.Connection] = None

    def initialize(self) -> None:
        """Create database directory and tables"""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = self.get_connection()
        conn.executescript(self.SCHEMA)
        conn.commit()

    def get_connection(self) -> sqlite3.Connection:
        """Get or create database connection"""
        if self.connection is None:
            self.connection = sqlite3.connect(
                str(self.db_path),
                detect_types=sqlite3.PARSE_DECLTYPES
            )
            # Enable foreign keys
            self.connection.execute("PRAGMA foreign_keys = ON")
            # Use Row factory for dict-like access
            self.connection.row_factory = sqlite3.Row
        return self.connection

    def close(self) -> None:
        """Close database connection"""
        if self.connection:
            self.connection.close()
            self.connection = None
```

---

### 3. Service Layer (`mathquest/services/`)

**Purpose**: Business logic and orchestration

**Characteristics**:
- Pure business logic (no I/O)
- Depends on repository protocols (DI)
- Stateless operations
- Unit testable with mocks

#### Service Classes

##### `scoring_service.py` - Points & Streaks
```python
from datetime import date, timedelta
from mathquest.domain.models import Profile
from mathquest.config.settings import settings

class ScoringService:
    """Calculate points, streaks, and rewards"""

    def calculate_points(self, attempts_needed: int) -> int:
        """Calculate points based on number of attempts"""
        if attempts_needed == 1:
            return settings.POINTS_FIRST_ATTEMPT
        elif attempts_needed == 2:
            return settings.POINTS_SECOND_ATTEMPT
        elif attempts_needed == 3:
            return settings.POINTS_THIRD_ATTEMPT
        else:
            return 0

    def update_streak(
        self,
        profile: Profile,
        session_date: date
    ) -> Profile:
        """
        Update current and longest streaks

        Rules:
        - Yesterday: increment streak
        - Today: no change (already counted)
        - Else: reset to 1
        """
        if profile.last_practice_date is None:
            # First session ever
            profile.current_streak = 1
        elif profile.last_practice_date == session_date:
            # Already played today
            pass
        elif profile.last_practice_date == session_date - timedelta(days=1):
            # Consecutive day
            profile.current_streak += 1
        else:
            # Streak broken
            profile.current_streak = 1

        # Update longest streak
        if profile.current_streak > profile.longest_streak:
            profile.longest_streak = profile.current_streak

        profile.last_practice_date = session_date
        return profile
```

##### `hint_service.py` - Hint Generation
```python
class HintService:
    """Generate educational hints for incorrect answers"""

    MAX_EXPLICIT_ADDITION = 10  # Max multiplier to show full addition

    def generate_hint(
        self,
        a: int,
        b: int,
        attempt_number: int
    ) -> str:
        """
        Generate repeated addition hint

        Examples:
        - 4×7 → "Think: 7 + 7 + 7 + 7 = ?"
        - 18×9 → "Think: 9 added together 18 times"
        """
        base_hint = self.format_repeated_addition(a, b)

        if attempt_number == 1:
            return f"💡 {base_hint}"
        else:
            return f"💡 {base_hint}\n   Keep trying! You've got this! 💪"

    def format_repeated_addition(self, a: int, b: int) -> str:
        """Format as repeated addition"""
        if a <= self.MAX_EXPLICIT_ADDITION:
            # Show full addition: "7 + 7 + 7 + 7 = ?"
            addition = " + ".join([str(b)] * a)
            return f"Think: {addition} = ?"
        else:
            # Show text: "9 added together 18 times"
            return f"Think: {b} added together {a} times"
```

##### `adaptive_service.py` - Problem Selection
```python
import random
from typing import List
from mathquest.domain.models import ProblemStats
from mathquest.domain.enums import PerformanceCategory
from mathquest.data.repositories import ProblemStatsRepository
from mathquest.config.settings import settings

class AdaptiveService:
    """Adaptive problem selection algorithm"""

    def __init__(self, problem_repo: ProblemStatsRepository):
        self.problem_repo = problem_repo

    def select_daily_problems(
        self,
        num_problems: int = None
    ) -> List[ProblemStats]:
        """
        Select problems weighted toward weak areas

        Algorithm:
        1. Categorize all problems by performance
        2. If many unattempted: balanced introduction
        3. Otherwise: adaptive (50% weak, 30% medium, 20% strong)
        """
        if num_problems is None:
            num_problems = settings.PROBLEMS_PER_SESSION

        all_problems = self.problem_repo.get_all_problems()

        # Categorize problems
        categorized = self._categorize_problems(all_problems)

        # Select based on state
        if len(categorized[PerformanceCategory.UNATTEMPTED]) > 50:
            selected = self._initial_selection(
                categorized,
                num_problems
            )
        else:
            selected = self._adaptive_selection(
                categorized,
                num_problems
            )

        # Shuffle to avoid pattern recognition
        random.shuffle(selected)
        return selected[:num_problems]

    def _categorize_problems(
        self,
        problems: List[ProblemStats]
    ) -> dict[PerformanceCategory, List[ProblemStats]]:
        """Categorize problems by performance"""
        categorized = {
            PerformanceCategory.WEAK: [],
            PerformanceCategory.MEDIUM: [],
            PerformanceCategory.STRONG: [],
            PerformanceCategory.UNATTEMPTED: []
        }

        for problem in problems:
            category = self._get_category(problem)
            categorized[category].append(problem)

        return categorized

    def _get_category(self, problem: ProblemStats) -> PerformanceCategory:
        """Get performance category for a problem"""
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
        categorized: dict,
        num_problems: int
    ) -> List[ProblemStats]:
        """Initial balanced selection (50/30/20 by difficulty)"""
        # Group by difficulty instead of performance
        easy = [p for p in categorized[PerformanceCategory.UNATTEMPTED]
                if p.multiplier_a <= 10]
        medium = [p for p in categorized[PerformanceCategory.UNATTEMPTED]
                  if 11 <= p.multiplier_a <= 15]
        hard = [p for p in categorized[PerformanceCategory.UNATTEMPTED]
                if 16 <= p.multiplier_a <= 20]

        easy_count = int(num_problems * settings.INITIAL_EASY_RATIO)
        medium_count = int(num_problems * settings.INITIAL_MEDIUM_RATIO)
        hard_count = num_problems - easy_count - medium_count

        selected = []
        selected.extend(random.sample(easy, min(easy_count, len(easy))))
        selected.extend(random.sample(medium, min(medium_count, len(medium))))
        selected.extend(random.sample(hard, min(hard_count, len(hard))))

        return selected

    def _adaptive_selection(
        self,
        categorized: dict,
        num_problems: int
    ) -> List[ProblemStats]:
        """Adaptive selection weighted toward weak areas"""
        weak = categorized[PerformanceCategory.WEAK]
        medium = categorized[PerformanceCategory.MEDIUM]
        strong = categorized[PerformanceCategory.STRONG]
        unattempted = categorized[PerformanceCategory.UNATTEMPTED]

        # Combine pools
        all_available = weak + medium + strong + unattempted

        weak_count = min(
            len(weak),
            int(num_problems * settings.ADAPTIVE_WEAK_RATIO)
        )
        medium_count = min(
            len(medium),
            int(num_problems * settings.ADAPTIVE_MEDIUM_RATIO)
        )
        strong_count = num_problems - weak_count - medium_count

        selected = []
        if weak:
            selected.extend(random.sample(weak, weak_count))
        if medium:
            selected.extend(random.sample(medium, medium_count))
        if strong or unattempted:
            remaining = strong + unattempted
            selected.extend(random.sample(
                remaining,
                min(strong_count, len(remaining))
            ))

        return selected
```

---

### 4. Presentation Layer (`mathquest/cli/`)

**Purpose**: User interface and interaction

**Characteristics**:
- Rich for beautiful CLI output
- Click for command routing
- Separation of concerns (commands, UI, prompts)
- Error handling and validation

#### CLI Structure

##### `cli/app.py` - Main Application
```python
import click
from mathquest.cli.commands import start, stats, reset

@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    🎮 MathQuest - Gamified multiplication practice for kids

    Master multiplication tables from 1×1 to 20×10 through
    daily challenges, streaks, and adaptive learning!
    """
    pass

# Register commands
cli.add_command(start.start)
cli.add_command(stats.stats)
cli.add_command(reset.reset)

def main():
    """Entry point for the CLI"""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo("\n\n👋 Goodbye!")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)
        raise

if __name__ == "__main__":
    main()
```

##### Rich UI Components (`cli/ui/formatters.py`)
```python
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from typing import Optional
from mathquest.domain.models import Profile, ProblemStats

console = Console()

def display_welcome(profile: Profile) -> None:
    """Display welcome panel with stats"""
    panel = Panel(
        f"[bold cyan]Welcome to MathQuest, {profile.name}![/]\n\n"
        f"🔥 Current Streak: [yellow]{profile.current_streak}[/] days\n"
        f"⭐ Total Points: [yellow]{profile.total_points}[/]",
        title="📊 Your Stats",
        border_style="cyan",
        padding=(1, 2)
    )
    console.print(panel)
    console.print()

def display_problem(
    num: int,
    total: int,
    problem: ProblemStats
) -> None:
    """Display a multiplication problem"""
    console.print(f"\n[bold]Problem {num}/{total}[/]")
    console.print(
        f"\n[bold cyan]{problem.multiplier_a} × {problem.multiplier_b} = ?[/]"
    )

def display_feedback(
    is_correct: bool,
    points: int,
    hint: Optional[str] = None,
    correct_answer: Optional[int] = None
) -> None:
    """Display feedback after answer"""
    if is_correct:
        console.print(f"\n[bold green]✓ Correct! +{points} points[/]")
    else:
        if hint:
            console.print(f"\n[yellow]✗ Not quite![/]")
            console.print(f"[dim]{hint}[/]")
        elif correct_answer is not None:
            console.print(
                f"\n[red]✗ The answer is {correct_answer}[/]"
            )
    console.print()

def display_summary(summary: dict) -> None:
    """Display session completion summary"""
    accuracy = (
        summary['correct'] / summary['total'] * 100
        if summary['total'] > 0
        else 0
    )

    panel_content = (
        f"[bold]Problems Correct: {summary['correct']}/{summary['total']} "
        f"({accuracy:.0f}%)[/]\n"
        f"Points Earned: [yellow]{summary['points']}[/]\n"
        f"Total Points: [yellow]{summary['total_points']}[/]\n\n"
        f"🔥 Streak: [yellow]{summary['streak']}[/] days!\n\n"
        f"[green]Great work! See you tomorrow![/]"
    )

    panel = Panel(
        panel_content,
        title="🎉 Challenge Complete! 🎉",
        border_style="green",
        padding=(1, 2)
    )
    console.print(panel)
```

---

## Dependency Injection

### ServiceContainer Pattern

```python
# mathquest/services/__init__.py

from pathlib import Path
from typing import Optional
from mathquest.config.settings import settings
from mathquest.data.database import Database
from mathquest.data.sqlite_repositories import (
    SQLiteProfileRepository,
    SQLiteProblemStatsRepository,
    SQLiteSessionRepository,
    SQLiteAttemptRepository
)
from mathquest.services.adaptive_service import AdaptiveService
from mathquest.services.scoring_service import ScoringService
from mathquest.services.hint_service import HintService
from mathquest.services.stats_service import StatsService
from mathquest.services.game_service import GameService

class ServiceContainer:
    """Dependency injection container"""

    def __init__(self, db_path: Optional[Path] = None):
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
        if not self.problem_repo.get_all_problems():
            self.problem_repo.initialize_problems()

        # Initialize services
        self.adaptive_service = AdaptiveService(self.problem_repo)
        self.scoring_service = ScoringService()
        self.hint_service = HintService()
        self.stats_service = StatsService(
            self.profile_repo,
            self.problem_repo,
            self.session_repo
        )
        self.game_service = GameService(
            self.profile_repo,
            self.problem_repo,
            self.session_repo,
            self.attempt_repo,
            self.adaptive_service,
            self.scoring_service,
            self.hint_service
        )

    def close(self) -> None:
        """Cleanup resources"""
        self.db.close()

# Global container instance
_container: Optional[ServiceContainer] = None

def get_container() -> ServiceContainer:
    """Get or create service container (singleton)"""
    global _container
    if _container is None:
        _container = ServiceContainer()
    return _container

def reset_container() -> None:
    """Reset container (useful for testing)"""
    global _container
    if _container:
        _container.close()
    _container = None
```

### Testing Strategy

```python
# tests/conftest.py

import pytest
from datetime import datetime, date
from typing import Optional, List, Dict
from mathquest.domain.models import Profile, ProblemStats
from mathquest.domain.enums import PerformanceCategory

@pytest.fixture
def in_memory_profile_repo():
    """In-memory profile repository for testing"""
    class InMemoryProfileRepository:
        def __init__(self):
            self.profile: Optional[Profile] = None

        def get_profile(self) -> Optional[Profile]:
            return self.profile

        def create_profile(self, name: str) -> Profile:
            self.profile = Profile(
                id=1,
                name=name,
                created_at=datetime.now(),
                total_points=0,
                current_streak=0,
                longest_streak=0
            )
            return self.profile

        def update_profile(self, profile: Profile) -> None:
            self.profile = profile

    return InMemoryProfileRepository()

@pytest.fixture
def in_memory_problem_repo():
    """In-memory problem stats repository"""
    class InMemoryProblemStatsRepository:
        def __init__(self):
            self.problems: Dict[tuple, ProblemStats] = {}
            self.initialize_problems()

        def initialize_problems(self) -> None:
            """Initialize all 200 problems"""
            problem_id = 1
            for a in range(1, 21):
                for b in range(1, 11):
                    key = (a, b)
                    self.problems[key] = ProblemStats(
                        id=problem_id,
                        multiplier_a=a,
                        multiplier_b=b
                    )
                    problem_id += 1

        def get_all_problems(self) -> List[ProblemStats]:
            return list(self.problems.values())

        def get_problem(self, a: int, b: int) -> Optional[ProblemStats]:
            return self.problems.get((a, b))

        def update_problem(self, stats: ProblemStats) -> None:
            key = (stats.multiplier_a, stats.multiplier_b)
            self.problems[key] = stats

        def get_by_performance(
            self,
            category: PerformanceCategory
        ) -> List[ProblemStats]:
            # Implementation here
            pass

    return InMemoryProblemStatsRepository()
```

---

## Technology Stack

### Core Dependencies

**Production**:
- **Python 3.8+**: Language
- **SQLite3**: Database (built-in)
- **Click 8.1+**: CLI framework
- **Rich 13.0+**: Terminal formatting

**Development**:
- **pytest 7.4+**: Testing framework
- **pytest-cov 4.1+**: Code coverage
- **mypy 1.5+**: Static type checking
- **black 23.7+**: Code formatting
- **ruff 0.0.285+**: Fast linting

### Tool Configuration

See `pyproject.toml` for complete configuration of:
- Package metadata
- Entry points
- pytest settings
- mypy settings
- black formatting
- ruff linting

---

## Implementation Phases

### Phase 1: Foundation (Days 1-2)
- [ ] Create project structure
- [ ] Set up `pyproject.toml`, `requirements.txt`
- [ ] Implement domain models (`models.py`, `enums.py`)
- [ ] Implement configuration (`settings.py`)
- [ ] Set up git, `.gitignore`

### Phase 2: Data Layer (Days 2-3)
- [ ] Implement `database.py` (schema, connection)
- [ ] Define repository protocols (`repositories.py`)
- [ ] Implement SQLite repositories
- [ ] Write repository tests
- [ ] Test database initialization

### Phase 3: Service Layer (Days 3-5)
- [ ] Implement `ScoringService` (unit tests)
- [ ] Implement `HintService` (unit tests)
- [ ] Implement `AdaptiveService` (unit tests)
- [ ] Implement `StatsService` (unit tests)
- [ ] Implement `GameService` (unit tests)
- [ ] Implement `ServiceContainer` (DI)

### Phase 4: Presentation Layer (Days 5-6)
- [ ] Implement Rich UI components
- [ ] Implement `start` command
- [ ] Implement `stats` command
- [ ] Implement `reset` command
- [ ] Wire up CLI app

### Phase 5: Testing & Polish (Days 6-7)
- [ ] Integration tests
- [ ] End-to-end testing
- [ ] Error handling
- [ ] Documentation (`README.md`)
- [ ] User acceptance testing

---

## Design Patterns

### 1. Repository Pattern
**Purpose**: Abstract data access
**Implementation**: Protocol-based repositories with SQLite implementations

### 2. Dependency Injection
**Purpose**: Enable testability and loose coupling
**Implementation**: ServiceContainer with protocol-based dependencies

### 3. Service Layer Pattern
**Purpose**: Encapsulate business logic
**Implementation**: Stateless service classes with clear responsibilities

### 4. Factory Pattern
**Purpose**: Create complex objects
**Implementation**: ServiceContainer acts as factory for services

### 5. Strategy Pattern (Future)
**Purpose**: Different hint strategies
**Implementation**: HintService can be extended with different strategies

---

## Key Design Decisions

### 1. Why Protocols over Abstract Base Classes?
- **More Pythonic**: Structural subtyping (duck typing)
- **No inheritance**: Cleaner implementations
- **Type safety**: Static type checking with mypy
- **Easy mocking**: Tests don't need complex mocking frameworks

### 2. Why Rich over colorama?
- **Superior formatting**: Tables, panels, progress bars
- **Kid-friendly**: Colorful, engaging output
- **Built-in prompts**: Input validation included
- **Modern**: Active development, great documentation

### 3. Why Click over argparse?
- **Decorator syntax**: Cleaner command definitions
- **Auto-generated help**: Better UX out of the box
- **Easier testing**: Commands are functions
- **Industry standard**: Used by Flask, Django, etc.

### 4. Why SQLite over files?
- **ACID transactions**: Data integrity
- **Query performance**: Indexes, joins
- **Standard library**: No external dependencies
- **Future-proof**: Can migrate to PostgreSQL if needed

### 5. Why separate Service from Repository?
- **Single Responsibility**: Clear separation of concerns
- **Testability**: Services can be tested with mock repos
- **Flexibility**: Can swap data sources without changing business logic
- **Maintainability**: Changes to persistence don't affect business rules

### 6. Layered Architecture Benefits
- **Dependency Direction**: All dependencies point inward
- **Domain Purity**: Domain layer has zero dependencies
- **Testability**: Each layer can be tested independently
- **Flexibility**: Can swap implementations at any layer

---

## Configuration Management

### Settings Class

```python
# mathquest/config/settings.py

from pathlib import Path
from dataclasses import dataclass

@dataclass
class Settings:
    """Application configuration (immutable)"""

    # Database
    DB_DIR: Path = Path.home() / ".mathquest"
    DB_PATH: Path = DB_DIR / "mathquest.db"

    # Game settings
    PROBLEMS_PER_SESSION: int = 12
    MAX_ATTEMPTS: int = 3

    # Problem range (1×1 to 20×10)
    MIN_MULTIPLIER: int = 1
    MAX_MULTIPLIER_A: int = 20
    MAX_MULTIPLIER_B: int = 10

    # Scoring
    POINTS_FIRST_ATTEMPT: int = 10
    POINTS_SECOND_ATTEMPT: int = 5
    POINTS_THIRD_ATTEMPT: int = 2

    # Performance thresholds
    WEAK_THRESHOLD: float = 0.70
    STRONG_THRESHOLD: float = 0.85
    MASTERY_THRESHOLD: float = 0.90

    # Adaptive algorithm ratios
    ADAPTIVE_WEAK_RATIO: float = 0.50
    ADAPTIVE_MEDIUM_RATIO: float = 0.30
    ADAPTIVE_STRONG_RATIO: float = 0.20

    # Initial distribution (before enough data)
    INITIAL_EASY_RATIO: float = 0.50    # 1-10 tables
    INITIAL_MEDIUM_RATIO: float = 0.30  # 11-15 tables
    INITIAL_HARD_RATIO: float = 0.20    # 16-20 tables

settings = Settings()
```

---

## Error Handling Strategy

### Approach
1. **Let it fail early**: Validate at system boundaries
2. **Rich error messages**: Help user understand what went wrong
3. **Graceful degradation**: Continue when possible
4. **Logging**: Track errors for debugging

### Error Handling Locations
- **CLI Layer**: User-friendly messages, input validation
- **Service Layer**: Business rule violations
- **Data Layer**: Database errors, connection issues
- **Domain Layer**: Invariant violations

---

## Performance Considerations

### Database
- **Indexes**: On frequently queried columns (accuracy_rate, session_date)
- **Connection pooling**: Single connection for CLI (sufficient for single user)
- **Prepared statements**: Prevent SQL injection, improve performance

### Algorithm
- **Problem selection**: O(n) where n=200, negligible
- **Statistics**: Calculated on-demand, cached in-memory during session
- **Session size**: 12 problems, memory footprint minimal

---

## Security Considerations

### Database
- **SQL Injection**: Use parameterized queries exclusively
- **File permissions**: Database directory restricted to user
- **No sensitive data**: No passwords, PII beyond name

### Input Validation
- **Type checking**: Enforce integer inputs
- **Range validation**: Multipliers within 1-20, 1-10
- **Sanitization**: Use Rich/Click built-in validation

---

## Future Enhancements (Phase 2+)

1. **Multiple user profiles**: Multi-user support
2. **Achievement badges**: Milestone rewards
3. **Timed challenges**: Speed mode
4. **Additional operations**: Division, addition, subtraction
5. **Web interface**: React frontend
6. **Cloud sync**: Cross-device progress
7. **Parent dashboard**: Detailed analytics
8. **Gamification**: Levels, experience points, unlockables

---

## References

- **Product Specification**: `spec.md`
- **Implementation Plan**: `/home/vishnu/.claude/plans/mighty-crunching-otter.md`
- **Python Type Hints**: [PEP 484](https://peps.python.org/pep-0484/)
- **Protocols**: [PEP 544](https://peps.python.org/pep-0544/)
- **Click Documentation**: https://click.palletsprojects.com/
- **Rich Documentation**: https://rich.readthedocs.io/

---

**Document Version**: 1.0
**Last Updated**: 2026-01-07
**Status**: Ready for Implementation
