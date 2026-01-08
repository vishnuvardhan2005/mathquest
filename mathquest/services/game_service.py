"""Game service - Daily challenge orchestration."""

from datetime import date, datetime
from typing import List, Optional, Tuple

from mathquest.config.settings import settings
from mathquest.data.repositories import (
    AttemptRepository,
    ProfileRepository,
    ProblemStatsRepository,
    SessionRepository,
)
from mathquest.domain.models import Attempt, ProblemStats, Session
from mathquest.services.adaptive_service import AdaptiveService
from mathquest.services.hint_service import HintService
from mathquest.services.scoring_service import ScoringService


class GameService:
    """Orchestrates the daily challenge flow.

    This is the main service that coordinates all game logic:
    - Checking eligibility to play
    - Starting new sessions
    - Processing answers and attempts
    - Updating statistics
    - Completing sessions
    """

    def __init__(
        self,
        profile_repo: ProfileRepository,
        problem_repo: ProblemStatsRepository,
        session_repo: SessionRepository,
        attempt_repo: AttemptRepository,
        adaptive_service: AdaptiveService,
        scoring_service: ScoringService,
        hint_service: HintService,
    ) -> None:
        """Initialize service.

        Args:
            profile_repo: Repository for profile data.
            problem_repo: Repository for problem statistics.
            session_repo: Repository for session history.
            attempt_repo: Repository for attempt logging.
            adaptive_service: Service for adaptive problem selection.
            scoring_service: Service for scoring calculations.
            hint_service: Service for hint generation.
        """
        self.profile_repo = profile_repo
        self.problem_repo = problem_repo
        self.session_repo = session_repo
        self.attempt_repo = attempt_repo
        self.adaptive_service = adaptive_service
        self.scoring_service = scoring_service
        self.hint_service = hint_service

    def can_play_today(self) -> bool:
        """Check if user can play today's challenge.

        Returns:
            True if no session exists for today, False otherwise.
        """
        today_session = self.session_repo.get_today_session()
        return today_session is None

    def start_challenge(self) -> Session:
        """Initialize a new challenge session.

        Creates and persists a session record.

        Returns:
            New session (persisted to database).

        Raises:
            ValueError: If challenge already completed today.
        """
        if not self.can_play_today():
            raise ValueError("Challenge already completed today")

        # Create session
        session = Session(
            id=0,  # Will be assigned when created
            session_date=date.today(),
            problems_attempted=0,
            problems_correct=0,
            points_earned=0,
            session_accuracy=0.0,
            completed_at=datetime.now(),  # Will be updated on completion
        )

        # Persist session immediately so we can log attempts
        return self.session_repo.create_session(session)

    def get_problems_for_session(self, session: Session) -> List[ProblemStats]:
        """Get problems for a session.

        Uses adaptive algorithm to select appropriate problems.

        Args:
            session: The session to get problems for.

        Returns:
            List of selected problems.
        """
        return self.adaptive_service.select_daily_problems()

    def process_answer(
        self,
        problem: ProblemStats,
        user_answer: int,
        attempt_number: int,
    ) -> Tuple[bool, int, Optional[str]]:
        """Process user's answer to a problem.

        Args:
            problem: The problem being answered.
            user_answer: User's answer.
            attempt_number: Which attempt this is (1, 2, 3).

        Returns:
            Tuple of (is_correct, points_awarded, hint).
            - is_correct: Whether answer was correct
            - points_awarded: Points earned (0 if incorrect)
            - hint: Hint string if wrong and attempts remain, None otherwise
        """
        correct_answer = problem.correct_answer
        is_correct = user_answer == correct_answer

        if is_correct:
            # Award points based on attempts needed
            points = self.scoring_service.calculate_points(attempt_number)
            return (True, points, None)
        else:
            # Wrong answer
            if attempt_number < settings.MAX_ATTEMPTS:
                # More attempts remaining - provide hint
                hint = self.hint_service.generate_hint(
                    problem.multiplier_a,
                    problem.multiplier_b,
                    attempt_number,
                )
                return (False, 0, hint)
            else:
                # No more attempts - no hint
                return (False, 0, None)

    def log_problem_attempt(
        self,
        session_id: int,
        problem: ProblemStats,
        user_answer: int,
        is_correct: bool,
        attempts_needed: int,
        points_awarded: int,
    ) -> None:
        """Log a completed problem attempt.

        Updates problem statistics and logs the attempt.

        Args:
            session_id: ID of the session.
            problem: Problem that was attempted.
            user_answer: Final answer provided.
            is_correct: Whether it was ultimately correct.
            attempts_needed: Number of attempts taken.
            points_awarded: Points earned.
        """
        # Update problem statistics
        problem.times_attempted += 1
        if is_correct:
            problem.times_correct += 1

        # Recalculate accuracy rate
        problem.accuracy_rate = problem.times_correct / problem.times_attempted
        problem.last_attempted = datetime.now()

        self.problem_repo.update_problem(problem)

        # Log the attempt
        attempt = Attempt(
            id=0,  # Will be assigned
            session_id=session_id,
            problem_id=problem.id,
            user_answer=user_answer,
            correct_answer=problem.correct_answer,
            is_correct=is_correct,
            attempts_needed=attempts_needed,
            points_awarded=points_awarded,
            timestamp=datetime.now(),
        )

        self.attempt_repo.log_attempt(attempt)

    def complete_session(
        self,
        session_id: int,
        problems_attempted: int,
        problems_correct: int,
        total_points: int,
    ) -> dict:
        """Finalize session and update profile.

        Args:
            session_id: ID of the session to complete.
            problems_attempted: Number of problems in session.
            problems_correct: Number answered correctly.
            total_points: Total points earned in session.

        Returns:
            Summary dictionary with session results.
        """
        # Calculate session accuracy
        accuracy = problems_correct / problems_attempted if problems_attempted > 0 else 0

        # Get and update existing session
        session = self.session_repo.get_session(session_id)
        if session is None:
            raise ValueError(f"Session {session_id} not found")

        session.problems_attempted = problems_attempted
        session.problems_correct = problems_correct
        session.points_earned = total_points
        session.session_accuracy = accuracy
        session.completed_at = datetime.now()

        saved_session = self.session_repo.update_session(session)

        # Update profile
        profile = self.profile_repo.get_profile()
        if profile is None:
            raise ValueError("Profile must exist before completing session")

        # Add points
        profile.total_points += total_points

        # Update streak
        profile = self.scoring_service.update_streak(profile, date.today())

        # Save updated profile
        self.profile_repo.update_profile(profile)

        # Return summary
        return {
            "session_id": saved_session.id,
            "total": problems_attempted,
            "correct": problems_correct,
            "accuracy": accuracy * 100,  # Convert to percentage
            "points": total_points,
            "total_points": profile.total_points,
            "streak": profile.current_streak,
            "longest_streak": profile.longest_streak,
        }
