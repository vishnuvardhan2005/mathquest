"""Tests for ScoringService."""

from datetime import date, datetime, timedelta

import pytest

from mathquest.domain.models import Profile


class TestScoringService:
    """Tests for ScoringService."""

    def test_calculate_points_first_attempt(self, scoring_service):
        """Test points for first attempt."""
        points = scoring_service.calculate_points(1)
        assert points == 10

    def test_calculate_points_second_attempt(self, scoring_service):
        """Test points for second attempt."""
        points = scoring_service.calculate_points(2)
        assert points == 5

    def test_calculate_points_third_attempt(self, scoring_service):
        """Test points for third attempt."""
        points = scoring_service.calculate_points(3)
        assert points == 2

    def test_calculate_points_no_attempts(self, scoring_service):
        """Test points when out of attempts."""
        points = scoring_service.calculate_points(4)
        assert points == 0

    def test_update_streak_first_session(self, scoring_service):
        """Test streak for first session ever."""
        profile = Profile(
            id=1,
            name="Test",
            created_at=datetime.now(),
            total_points=0,
            current_streak=0,
            longest_streak=0,
            last_practice_date=None,
        )

        updated = scoring_service.update_streak(profile, date.today())

        assert updated.current_streak == 1
        assert updated.longest_streak == 1
        assert updated.last_practice_date == date.today()

    def test_update_streak_consecutive_days(self, scoring_service):
        """Test streak for consecutive days."""
        yesterday = date.today() - timedelta(days=1)

        profile = Profile(
            id=1,
            name="Test",
            created_at=datetime.now(),
            current_streak=3,
            longest_streak=5,
            last_practice_date=yesterday,
        )

        updated = scoring_service.update_streak(profile, date.today())

        assert updated.current_streak == 4
        assert updated.longest_streak == 5  # Not exceeded yet
        assert updated.last_practice_date == date.today()

    def test_update_streak_broken(self, scoring_service):
        """Test streak reset when broken."""
        three_days_ago = date.today() - timedelta(days=3)

        profile = Profile(
            id=1,
            name="Test",
            created_at=datetime.now(),
            current_streak=5,
            longest_streak=10,
            last_practice_date=three_days_ago,
        )

        updated = scoring_service.update_streak(profile, date.today())

        assert updated.current_streak == 1  # Reset
        assert updated.longest_streak == 10  # Preserved
        assert updated.last_practice_date == date.today()

    def test_update_streak_same_day(self, scoring_service):
        """Test streak when playing again same day."""
        profile = Profile(
            id=1,
            name="Test",
            created_at=datetime.now(),
            current_streak=3,
            longest_streak=5,
            last_practice_date=date.today(),
        )

        updated = scoring_service.update_streak(profile, date.today())

        # Streak should not change
        assert updated.current_streak == 3
        assert updated.longest_streak == 5

    def test_update_streak_new_longest(self, scoring_service):
        """Test updating longest streak."""
        yesterday = date.today() - timedelta(days=1)

        profile = Profile(
            id=1,
            name="Test",
            created_at=datetime.now(),
            current_streak=10,
            longest_streak=10,
            last_practice_date=yesterday,
        )

        updated = scoring_service.update_streak(profile, date.today())

        assert updated.current_streak == 11
        assert updated.longest_streak == 11  # Updated!
