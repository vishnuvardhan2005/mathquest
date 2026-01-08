"""Hint service - Educational hint generation."""

from mathquest.config.settings import settings


class HintService:
    """Generate educational hints for incorrect answers.

    Uses repeated addition strategy to help children understand
    multiplication as repeated addition.
    """

    def generate_hint(self, a: int, b: int, attempt_number: int) -> str:
        """Generate repeated addition hint.

        Examples:
        - 4×7 → "💡 Think: 7 + 7 + 7 + 7 = ?"
        - 18×9 → "💡 Think: 9 added together 18 times"

        For attempt 2+, adds encouragement message.

        Args:
            a: First multiplier.
            b: Second multiplier.
            attempt_number: Which attempt this is (1, 2, 3).

        Returns:
            Hint string with emoji and encouragement.
        """
        base_hint = self.format_repeated_addition(a, b)

        if attempt_number == 1:
            return f"💡 {base_hint}"
        else:
            # Add encouragement for subsequent attempts
            return f"💡 {base_hint}\n   Keep trying! You've got this! 💪"

    def format_repeated_addition(self, a: int, b: int) -> str:
        """Format as repeated addition.

        Args:
            a: First multiplier (number of times to add).
            b: Second multiplier (number being added).

        Returns:
            Formatted hint string.
        """
        if a <= settings.MAX_EXPLICIT_ADDITION:
            # Show full addition: "7 + 7 + 7 + 7 = ?"
            addition = " + ".join([str(b)] * a)
            return f"Think: {addition} = ?"
        else:
            # Show text: "9 added together 18 times"
            return f"Think: {b} added together {a} times"
