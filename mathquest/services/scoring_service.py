"""Scoring service - Points and streaks calculation."""

from datetime import date, timedelta

from mathquest.config.settings import settings
from mathquest.domain.models import Profile


class ScoringService:
    """Calculate points, streaks, and rewards.

    This service handles all scoring logic including:
    - Points calculation based on attempts needed
    - Streak tracking (consecutive days)
    - Longest streak updates
    """

    def calculate_points(self, attempts_needed: int) -> int:
        """Calculate points based on number of attempts.

        Args:
            attempts_needed: Number of attempts before correct answer (1-3).

        Returns:
            Points awarded (10, 5, 2, or 0).
        """
        if attempts_needed == 1:
            return settings.POINTS_FIRST_ATTEMPT
        elif attempts_needed == 2:
            return settings.POINTS_SECOND_ATTEMPT
        elif attempts_needed == 3:
            return settings.POINTS_THIRD_ATTEMPT
        else:
            return 0

    def update_streak(self, profile: Profile, session_date: date) -> Profile:
        """Update current and longest streaks.

        Rules:
        - If last practice was yesterday: increment streak
        - If last practice was today: no change (already counted)
        - Else: reset to 1 (streak broken)
        - Update longest streak if current exceeds it

        Args:
            profile: User profile to update.
            session_date: Date of the session being completed.

        Returns:
            Updated profile with new streak values.
        """
        if profile.last_practice_date is None:
            # First session ever
            profile.current_streak = 1
        elif profile.last_practice_date == session_date:
            # Already played today - no change to streak
            pass
        elif profile.last_practice_date == session_date - timedelta(days=1):
            # Consecutive day - increment streak
            profile.current_streak += 1
        else:
            # Streak broken - reset to 1
            profile.current_streak = 1

        # Update longest streak if current exceeds it
        if profile.current_streak > profile.longest_streak:
            profile.longest_streak = profile.current_streak

        # Update last practice date
        profile.last_practice_date = session_date

        return profile
