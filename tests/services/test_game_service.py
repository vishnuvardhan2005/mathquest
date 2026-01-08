"""Tests for GameService."""

from datetime import date

import pytest


class TestGameService:
    """Tests for GameService."""

    def test_can_play_today_no_session(self, game_service):
        """Test can play when no session today."""
        assert game_service.can_play_today() is True

    def test_can_play_today_session_exists(
        self, game_service, session_repo
    ):
        """Test cannot play when session exists."""
        from mathquest.domain.models import Session
        from datetime import datetime

        # Create today's session
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=12,
            problems_correct=10,
            points_earned=110,
            session_accuracy=0.833,
            completed_at=datetime.now(),
        )
        session_repo.create_session(session)

        assert game_service.can_play_today() is False

    def test_start_challenge(self, game_service):
        """Test starting a new challenge."""
        session = game_service.start_challenge()

        assert session.id > 0  # Persisted immediately
        assert session.session_date == date.today()
        assert session.problems_attempted == 0
        assert session.problems_correct == 0
        assert session.points_earned == 0

    def test_start_challenge_already_played(
        self, game_service, session_repo
    ):
        """Test starting challenge when already played today."""
        from mathquest.domain.models import Session
        from datetime import datetime

        # Create today's session
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=12,
            problems_correct=10,
            points_earned=110,
            session_accuracy=0.833,
            completed_at=datetime.now(),
        )
        session_repo.create_session(session)

        with pytest.raises(ValueError, match="already completed"):
            game_service.start_challenge()

    def test_get_problems_for_session(self, game_service):
        """Test getting problems for session."""
        session = game_service.start_challenge()
        problems = game_service.get_problems_for_session(session)

        assert len(problems) == 12  # Default settings
        # All problems should be unique
        problem_ids = [p.id for p in problems]
        assert len(problem_ids) == len(set(problem_ids))

    def test_process_answer_correct_first_attempt(
        self, game_service, problem_repo
    ):
        """Test processing correct answer on first attempt."""
        problem = problem_repo.get_problem(3, 4)
        assert problem is not None

        is_correct, points, hint = game_service.process_answer(
            problem, 12, 1  # 3 × 4 = 12
        )

        assert is_correct is True
        assert points == 10  # First attempt
        assert hint is None

    def test_process_answer_wrong_with_retry(
        self, game_service, problem_repo
    ):
        """Test processing wrong answer with retry available."""
        problem = problem_repo.get_problem(3, 4)
        assert problem is not None

        is_correct, points, hint = game_service.process_answer(
            problem, 99, 1  # Wrong answer, attempt 1
        )

        assert is_correct is False
        assert points == 0
        assert hint is not None
        assert "💡" in hint

    def test_process_answer_wrong_no_retry(
        self, game_service, problem_repo
    ):
        """Test processing wrong answer with no retry left."""
        problem = problem_repo.get_problem(3, 4)
        assert problem is not None

        is_correct, points, hint = game_service.process_answer(
            problem, 99, 3  # Wrong answer, final attempt
        )

        assert is_correct is False
        assert points == 0
        assert hint is None  # No more hints

    def test_log_problem_attempt(
        self, game_service, session_repo, problem_repo
    ):
        """Test logging a problem attempt."""
        from mathquest.domain.models import Session
        from datetime import datetime

        # Create session
        session = Session(
            id=0,
            session_date=date.today(),
            problems_attempted=1,
            problems_correct=1,
            points_earned=10,
            session_accuracy=1.0,
            completed_at=datetime.now(),
        )
        created_session = session_repo.create_session(session)

        # Get problem
        problem = problem_repo.get_problem(5, 6)
        assert problem is not None

        # Log attempt
        game_service.log_problem_attempt(
            session_id=created_session.id,
            problem=problem,
            user_answer=30,
            is_correct=True,
            attempts_needed=1,
            points_awarded=10,
        )

        # Verify problem stats updated
        updated_problem = problem_repo.get_problem(5, 6)
        assert updated_problem is not None
        assert updated_problem.times_attempted == 1
        assert updated_problem.times_correct == 1
        assert updated_problem.accuracy_rate == 1.0

    def test_complete_session(
        self, game_service, profile_repo, session_repo
    ):
        """Test completing a session."""
        # Create profile first
        profile_repo.create_profile("TestUser")

        # Start a session first
        session = game_service.start_challenge()

        # Complete session
        summary = game_service.complete_session(
            session_id=session.id,
            problems_attempted=12,
            problems_correct=10,
            total_points=110,
        )

        # Verify summary
        assert summary["total"] == 12
        assert summary["correct"] == 10
        assert summary["accuracy"] == pytest.approx(83.33, rel=0.1)
        assert summary["points"] == 110
        assert summary["total_points"] == 110
        assert summary["streak"] == 1

        # Verify session created
        sessions = session_repo.get_recent_sessions(limit=1)
        assert len(sessions) == 1
        assert sessions[0].problems_attempted == 12
        assert sessions[0].problems_correct == 10

        # Verify profile updated
        profile = profile_repo.get_profile()
        assert profile is not None
        assert profile.total_points == 110
        assert profile.current_streak == 1
