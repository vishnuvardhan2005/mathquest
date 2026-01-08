"""Tests for HintService."""


class TestHintService:
    """Tests for HintService."""

    def test_generate_hint_first_attempt(self, hint_service):
        """Test hint for first attempt."""
        hint = hint_service.generate_hint(4, 7, 1)

        assert "💡" in hint
        assert "7 + 7 + 7 + 7" in hint
        assert "?" in hint
        # Should not have encouragement on first attempt
        assert "Keep trying" not in hint

    def test_generate_hint_second_attempt(self, hint_service):
        """Test hint for second attempt."""
        hint = hint_service.generate_hint(4, 7, 2)

        assert "💡" in hint
        assert "7 + 7 + 7 + 7" in hint
        assert "Keep trying" in hint  # Has encouragement
        assert "💪" in hint

    def test_format_repeated_addition_small(self, hint_service):
        """Test formatting for small multiplier."""
        hint = hint_service.format_repeated_addition(4, 7)

        assert hint == "Think: 7 + 7 + 7 + 7 = ?"

    def test_format_repeated_addition_five(self, hint_service):
        """Test formatting for multiplier of 5."""
        hint = hint_service.format_repeated_addition(5, 9)

        assert hint == "Think: 9 + 9 + 9 + 9 + 9 = ?"

    def test_format_repeated_addition_large(self, hint_service):
        """Test formatting for large multiplier."""
        hint = hint_service.format_repeated_addition(18, 9)

        # Should use text format for large numbers
        assert "18 times" in hint or "together 18 times" in hint
        assert "9" in hint
        # Should not show explicit addition
        assert "+" not in hint

    def test_format_repeated_addition_boundary(self, hint_service):
        """Test formatting at boundary (10)."""
        hint = hint_service.format_repeated_addition(10, 5)

        # 10 is still small enough for explicit addition
        assert "5 + 5 + 5 + 5 + 5 + 5 + 5 + 5 + 5 + 5" in hint

    def test_format_repeated_addition_just_over_boundary(self, hint_service):
        """Test formatting just over boundary (11)."""
        hint = hint_service.format_repeated_addition(11, 8)

        # 11 is too large, should use text format
        assert "8 added together 11 times" in hint
        assert "+" not in hint
