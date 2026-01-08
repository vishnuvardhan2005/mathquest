"""Reset progress command."""

import click

from mathquest.cli.ui.console import console
from mathquest.cli.ui.formatters import display_error
from mathquest.cli.ui.prompts import confirm_reset
from mathquest.config.settings import settings


@click.command()
def reset() -> None:
    """Reset all progress and start fresh.

    This will permanently delete:
    - Your profile
    - All problem statistics
    - Session history
    - All progress data

    This action cannot be undone!
    """
    try:
        # Check if database exists
        if not settings.DB_PATH.exists():
            console.print()
            console.print(
                "[yellow]No data to reset. Database does not exist.[/]"
            )
            console.print(
                "[dim]Run [bold]mathquest start[/bold] to create your profile.[/]"
            )
            console.print()
            return

        # Confirm with user
        if not confirm_reset():
            console.print()
            console.print("[green]Reset cancelled. Your data is safe![/]")
            console.print()
            return

        # Delete the database file
        settings.DB_PATH.unlink()

        # Success message
        console.print()
        console.print("[green]✓ All data has been reset successfully![/]")
        console.print()
        console.print(
            "[cyan]Run [bold]mathquest start[/bold] to create a new profile "
            "and begin your multiplication journey![/]"
        )
        console.print()

    except PermissionError:
        display_error(
            "Permission denied. Unable to delete database file. "
            "Check file permissions."
        )

    except Exception as e:
        display_error(f"An error occurred during reset: {e}")
