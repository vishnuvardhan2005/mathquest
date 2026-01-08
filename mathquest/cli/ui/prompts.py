"""Rich input prompts with validation."""

from typing import Optional

from rich.prompt import IntPrompt, Prompt

from mathquest.cli.ui.console import console


def prompt_name() -> str:
    """Prompt for user name at first-time setup.

    Returns:
        User's name.
    """
    console.print()
    name = Prompt.ask("[cyan]What's your name?[/]")
    console.print()
    return name.strip()


def prompt_answer() -> Optional[int]:
    """Prompt for problem answer with validation.

    Handles invalid input gracefully and allows Ctrl+C to quit.

    Returns:
        User's answer as integer, or None if interrupted.
    """
    while True:
        try:
            answer = IntPrompt.ask("[cyan]Your answer[/]")
            return answer
        except ValueError:
            console.print("[red]Please enter a number![/]")
        except KeyboardInterrupt:
            # User pressed Ctrl+C
            return None


def confirm_reset() -> bool:
    """Confirm reset action with user.

    Returns:
        True if user confirms, False otherwise.
    """
    console.print()
    console.print(
        "[yellow]⚠️  Warning: This will delete all your progress![/]"
    )
    console.print("[dim]Your profile, statistics, and session history will be reset.[/]")
    console.print()

    response = Prompt.ask(
        "[bold]Are you sure you want to continue?[/]",
        choices=["yes", "no"],
        default="no",
    )

    return response == "yes"


def prompt_ready() -> bool:
    """Prompt user to press Enter when ready to start.

    Returns:
        True when user is ready (pressed Enter).
    """
    try:
        Prompt.ask(
            "[dim]Press Enter when you're ready to start[/]",
            default="",
            show_default=False,
        )
        return True
    except KeyboardInterrupt:
        return False


def prompt_continue() -> bool:
    """Ask if user wants to continue after interruption.

    Returns:
        True if user wants to continue, False to quit.
    """
    console.print()
    response = Prompt.ask(
        "[yellow]Do you want to continue?[/]",
        choices=["yes", "no"],
        default="yes",
    )
    return response == "yes"
