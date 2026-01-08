"""MathQuest CLI application."""

import click

from mathquest.cli.commands import reset, start, stats


@click.group()
@click.version_option(version="1.0.0", prog_name="MathQuest")
def cli() -> None:
    """MathQuest - Gamified multiplication practice for kids.

    Master multiplication tables from 1×1 to 20×10 through daily challenges,
    adaptive learning, and streak tracking!

    \b
    Commands:
        start   Start today's multiplication challenge
        stats   View your progress and statistics
        reset   Reset all progress and start fresh

    \b
    Examples:
        mathquest start              # Begin today's challenge
        mathquest stats              # View overview statistics
        mathquest stats --detailed   # View detailed breakdown
        mathquest stats --weak       # View weak areas
        mathquest stats --history    # View session history
        mathquest reset              # Reset all progress
    """
    pass


# Register commands
cli.add_command(start)
cli.add_command(stats)
cli.add_command(reset)


def main() -> None:
    """Entry point for the CLI application."""
    cli()


if __name__ == "__main__":
    main()
