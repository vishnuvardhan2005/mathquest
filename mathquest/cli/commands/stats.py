"""Statistics display command."""

import click

from mathquest.cli.ui.console import console
from mathquest.cli.ui.formatters import (
    display_detailed_stats,
    display_error,
    display_overview_stats,
    display_session_history,
    display_weak_areas,
)
from mathquest.services import get_container


@click.command()
@click.option(
    "--detailed",
    is_flag=True,
    help="Show detailed problem distribution breakdown",
)
@click.option(
    "--weak",
    is_flag=True,
    help="Show only weak areas (problems with <70% accuracy)",
)
@click.option(
    "--history",
    is_flag=True,
    help="Show recent session history",
)
def stats(detailed: bool, weak: bool, history: bool) -> None:
    """Display your progress statistics.

    By default, shows an overview of your performance.
    Use options to view specific breakdowns.

    \b
    Examples:
        mathquest stats              # Overview
        mathquest stats --detailed   # Detailed distribution
        mathquest stats --weak       # Weak areas only
        mathquest stats --history    # Session history
    """
    container = None

    try:
        # Initialize service container
        container = get_container()

        # Check if profile exists
        profile = container.profile_repo.get_profile()

        if profile is None:
            console.print()
            console.print(
                "[yellow]No profile found. Run [bold]mathquest start[/bold] "
                "to create your profile and begin practicing![/]"
            )
            console.print()
            return

        # Display requested stats
        stats_service = container.stats_service

        if weak:
            # Show only weak areas
            display_weak_areas(stats_service)

        elif history:
            # Show session history
            display_session_history(stats_service)

        elif detailed:
            # Show detailed stats with distribution
            display_detailed_stats(stats_service)

        else:
            # Default: show overview
            display_overview_stats(stats_service)

    except Exception as e:
        # Handle unexpected errors
        display_error(f"An error occurred while loading statistics: {e}")

    finally:
        # Clean up
        if container is not None:
            container.close()
