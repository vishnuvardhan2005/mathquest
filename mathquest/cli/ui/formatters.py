"""Rich UI formatters for displaying game information."""

from typing import List, Optional

from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from mathquest.cli.ui.console import console
from mathquest.domain.models import Profile, ProblemStats, Session
from mathquest.services.stats_service import StatsService


def display_welcome(profile: Profile) -> None:
    """Display welcome panel with current stats.

    Args:
        profile: User profile with current stats.
    """
    content = (
        f"[bold cyan]Welcome to MathQuest, {profile.name}![/]\n\n"
        f"🔥 Current Streak: [yellow]{profile.current_streak}[/] days\n"
        f"⭐ Total Points: [yellow]{profile.total_points}[/]"
    )

    panel = Panel(
        content,
        title="📊 Your Stats",
        border_style="cyan",
        padding=(1, 2),
    )

    console.print()
    console.print(panel)
    console.print()


def display_challenge_start(num_problems: int) -> None:
    """Display challenge start message.

    Args:
        num_problems: Number of problems in the challenge.
    """
    console.print(
        f"[bold green]Today's Challenge: {num_problems} problems[/]"
    )
    console.print()
    console.print("[dim]Press Ctrl+C at any time to quit[/]")
    console.print()


def display_problem(
    current: int, total: int, problem: ProblemStats
) -> None:
    """Display a multiplication problem.

    Args:
        current: Current problem number (1-indexed).
        total: Total number of problems.
        problem: The problem to display.
    """
    console.print()
    console.print(f"[bold]Problem {current}/{total}[/]")
    console.print()
    console.print(
        f"[bold cyan]{problem.multiplier_a} × {problem.multiplier_b} = ?[/]"
    )


def display_correct(points: int) -> None:
    """Display correct answer feedback.

    Args:
        points: Points awarded.
    """
    console.print()
    console.print(f"[bold green]✓ Correct! +{points} points[/]")


def display_incorrect(
    hint: Optional[str] = None,
    correct_answer: Optional[int] = None,
) -> None:
    """Display incorrect answer feedback.

    Args:
        hint: Hint string if retry available.
        correct_answer: Correct answer if no retries left.
    """
    console.print()

    if hint:
        console.print("[yellow]✗ Not quite![/]")
        console.print(f"[dim]{hint}[/]")
    elif correct_answer is not None:
        console.print(f"[red]✗ The answer is {correct_answer}[/]")


def display_session_summary(summary: dict) -> None:
    """Display session completion summary.

    Args:
        summary: Summary dictionary with session results.
    """
    console.print()

    content = (
        f"[bold]Problems Correct: {summary['correct']}/{summary['total']} "
        f"({summary['accuracy']:.0f}%)[/]\n"
        f"Points Earned: [yellow]{summary['points']}[/]\n"
        f"Total Points: [yellow]{summary['total_points']}[/]\n\n"
        f"🔥 Streak: [yellow]{summary['streak']}[/] days!\n"
    )

    # Add encouragement based on performance
    accuracy = summary['accuracy']
    if accuracy == 100:
        content += "\n[bold green]Perfect score! Outstanding! 🌟[/]"
    elif accuracy >= 90:
        content += "\n[bold green]Excellent work! 🎉[/]"
    elif accuracy >= 75:
        content += "\n[green]Great job! Keep it up! 👍[/]"
    else:
        content += "\n[cyan]Good effort! Practice makes perfect! 💪[/]"

    panel = Panel(
        content,
        title="🎉 Challenge Complete! 🎉",
        border_style="green",
        padding=(1, 2),
    )

    console.print(panel)
    console.print()
    console.print("[dim]See you tomorrow! 👋[/]")
    console.print()


def display_overview_stats(stats_service: StatsService) -> None:
    """Display overview statistics.

    Args:
        stats_service: Stats service for fetching data.
    """
    overview = stats_service.get_overview_stats()

    # Main stats table
    table = Table(title="📊 MathQuest Progress Report", show_header=False)
    table.add_column("Metric", style="cyan", width=30)
    table.add_column("Value", style="yellow")

    table.add_row("Total Problems Solved", str(overview["total_solved"]))
    table.add_row(
        "Overall Accuracy", f"{overview['accuracy']:.1f}%"
    )
    table.add_row("Total Points", str(overview["total_points"]))
    table.add_row(
        "Current Streak", f"{overview['current_streak']} days 🔥"
    )
    table.add_row(
        "Longest Streak", f"{overview['longest_streak']} days"
    )

    console.print()
    console.print(table)

    # Weak areas
    weak = stats_service.get_weak_areas(limit=5)
    if weak:
        console.print()
        console.print("[yellow]🎯 Areas to Work On:[/]")
        for problem in weak:
            console.print(
                f"  • [yellow]{problem.multiplier_a} × {problem.multiplier_b}[/] "
                f"([dim]{problem.accuracy_rate * 100:.0f}% accuracy[/])"
            )

    # Mastered count
    mastered = stats_service.get_mastered_count()
    console.print()
    console.print(
        f"[green]✨ Mastered Facts: {mastered}/200 ({mastered * 100 / 200:.0f}%)[/]"
    )
    console.print()


def display_detailed_stats(stats_service: StatsService) -> None:
    """Display detailed statistics breakdown.

    Args:
        stats_service: Stats service for fetching data.
    """
    # Show overview first
    display_overview_stats(stats_service)

    # Problem distribution
    dist = stats_service.get_problem_distribution()

    console.print("[bold cyan]Problem Distribution:[/]")
    console.print()

    dist_table = Table(show_header=True)
    dist_table.add_column("Category", style="cyan")
    dist_table.add_column("Count", justify="right", style="yellow")
    dist_table.add_column("Percentage", justify="right", style="dim")

    dist_table.add_row(
        "Unattempted",
        str(dist["unattempted"]),
        f"{dist['unattempted'] * 100 / 200:.0f}%",
    )
    dist_table.add_row(
        "Weak (<70%)",
        str(dist["weak"]),
        f"{dist['weak'] * 100 / 200:.0f}%",
    )
    dist_table.add_row(
        "Medium (70-85%)",
        str(dist["medium"]),
        f"{dist['medium'] * 100 / 200:.0f}%",
    )
    dist_table.add_row(
        "Strong (85-90%)",
        str(dist["strong"]),
        f"{dist['strong'] * 100 / 200:.0f}%",
    )
    dist_table.add_row(
        "Mastered (≥90%)",
        str(dist["mastered"]),
        f"{dist['mastered'] * 100 / 200:.0f}%",
    )

    console.print(dist_table)
    console.print()


def display_weak_areas(stats_service: StatsService) -> None:
    """Display weak areas only.

    Args:
        stats_service: Stats service for fetching data.
    """
    weak = stats_service.get_weak_areas(limit=20)

    if not weak:
        console.print()
        console.print(
            "[green]🎉 Great news! No weak areas found![/]"
        )
        console.print()
        return

    console.print()
    console.print(f"[yellow]🎯 Weak Areas ({len(weak)} problems):[/]")
    console.print()

    # Create table
    table = Table()
    table.add_column("Problem", style="yellow")
    table.add_column("Attempted", justify="right", style="cyan")
    table.add_column("Correct", justify="right", style="green")
    table.add_column("Accuracy", justify="right", style="red")

    for problem in weak:
        table.add_row(
            f"{problem.multiplier_a} × {problem.multiplier_b}",
            str(problem.times_attempted),
            str(problem.times_correct),
            f"{problem.accuracy_rate * 100:.0f}%",
        )

    console.print(table)
    console.print()
    console.print(
        "[dim]💡 Focus on these problems in your next sessions![/]"
    )
    console.print()


def display_session_history(stats_service: StatsService) -> None:
    """Display session history.

    Args:
        stats_service: Stats service for fetching data.
    """
    sessions = stats_service.get_recent_sessions(limit=10)

    if not sessions:
        console.print()
        console.print("[yellow]No session history yet. Start playing![/]")
        console.print()
        return

    console.print()
    console.print(f"[cyan]📅 Recent Sessions ({len(sessions)}):[/]")
    console.print()

    # Create table
    table = Table()
    table.add_column("Date", style="cyan")
    table.add_column("Problems", justify="right")
    table.add_column("Correct", justify="right", style="green")
    table.add_column("Accuracy", justify="right", style="yellow")
    table.add_column("Points", justify="right", style="yellow")

    for session in sessions:
        table.add_row(
            str(session.session_date),
            str(session.problems_attempted),
            str(session.problems_correct),
            f"{session.session_accuracy * 100:.0f}%",
            str(session.points_earned),
        )

    console.print(table)
    console.print()


def display_already_played() -> None:
    """Display message when challenge already completed today."""
    console.print()
    panel = Panel(
        "[yellow]You've already completed today's challenge![/]\n\n"
        "[dim]Come back tomorrow for a new challenge![/]\n\n"
        "[cyan]Try `mathquest stats` to see your progress![/]",
        title="✓ All Done for Today!",
        border_style="yellow",
        padding=(1, 2),
    )
    console.print(panel)
    console.print()


def display_error(message: str) -> None:
    """Display error message.

    Args:
        message: Error message to display.
    """
    console.print()
    console.print(f"[red]❌ Error: {message}[/]")
    console.print()


def display_first_time_setup(name: str) -> None:
    """Display first-time setup complete message.

    Args:
        name: User's name.
    """
    console.print()
    panel = Panel(
        f"[bold green]Welcome to MathQuest, {name}![/]\n\n"
        "[cyan]Your profile has been created![/]\n\n"
        "[dim]You'll practice multiplication from 1×1 to 20×10.[/]\n"
        "[dim]Complete daily challenges to build your streak and earn points![/]",
        title="🎮 Let's Get Started!",
        border_style="green",
        padding=(1, 2),
    )
    console.print(panel)
    console.print()
