"""CLI UI components - Rich formatters and prompts."""

from mathquest.cli.ui.console import console
from mathquest.cli.ui.formatters import (
    display_already_played,
    display_challenge_start,
    display_correct,
    display_detailed_stats,
    display_error,
    display_first_time_setup,
    display_incorrect,
    display_overview_stats,
    display_problem,
    display_session_history,
    display_session_summary,
    display_weak_areas,
    display_welcome,
)
from mathquest.cli.ui.prompts import (
    confirm_reset,
    prompt_answer,
    prompt_continue,
    prompt_name,
    prompt_ready,
)

__all__ = [
    "console",
    "display_already_played",
    "display_challenge_start",
    "display_correct",
    "display_detailed_stats",
    "display_error",
    "display_first_time_setup",
    "display_incorrect",
    "display_overview_stats",
    "display_problem",
    "display_session_history",
    "display_session_summary",
    "display_weak_areas",
    "display_welcome",
    "confirm_reset",
    "prompt_answer",
    "prompt_continue",
    "prompt_name",
    "prompt_ready",
]
