"""Daily challenge command."""

from typing import Optional

import click

from mathquest.cli.ui.console import console
from mathquest.cli.ui.formatters import (
    display_already_played,
    display_challenge_start,
    display_correct,
    display_error,
    display_first_time_setup,
    display_incorrect,
    display_problem,
    display_session_summary,
    display_welcome,
)
from mathquest.cli.ui.prompts import prompt_answer, prompt_name, prompt_ready
from mathquest.config.settings import settings
from mathquest.domain.models import Profile, ProblemStats, Session
from mathquest.services import get_container


@click.command()
def start() -> None:
    """Start today's multiplication challenge.

    Runs a daily practice session with adaptive problem selection.
    Track your progress, earn points, and build your streak!
    """
    container = None

    try:
        # Initialize service container
        container = get_container()

        # Get or create profile
        profile = container.profile_repo.get_profile()

        if profile is None:
            # First-time setup
            name = prompt_name()
            if not name:
                console.print("[yellow]Name cannot be empty. Please try again.[/]")
                return

            profile = container.profile_repo.create_profile(name)
            display_first_time_setup(name)

        # Check if already played today
        if not container.game_service.can_play_today():
            display_already_played()
            return

        # Display welcome
        display_welcome(profile)

        # Ask if ready
        if not prompt_ready():
            console.print()
            console.print("[yellow]Come back when you're ready![/]")
            console.print()
            return

        # Start challenge
        session = container.game_service.start_challenge()
        problems = container.game_service.get_problems_for_session(session)

        display_challenge_start(len(problems))

        # Track session progress
        total_points = 0
        problems_correct = 0

        # Challenge loop
        for idx, problem in enumerate(problems):
            display_problem(idx + 1, len(problems), problem)

            # Try up to max attempts
            correct_answer = problem.correct_answer
            attempt_number = 0
            answered_correctly = False

            while attempt_number < settings.MAX_ATTEMPTS:
                attempt_number += 1

                # Get answer
                user_answer = prompt_answer()

                # Handle Ctrl+C
                if user_answer is None:
                    console.print()
                    console.print("[yellow]Challenge interrupted.[/]")
                    console.print(
                        "[dim]Your progress has not been saved. "
                        "Complete the full challenge to save results.[/]"
                    )
                    console.print()
                    return

                # Process answer
                is_correct, points, hint = container.game_service.process_answer(
                    problem, user_answer, attempt_number
                )

                if is_correct:
                    # Correct!
                    display_correct(points)
                    answered_correctly = True
                    total_points += points
                    problems_correct += 1

                    # Log the attempt
                    container.game_service.log_problem_attempt(
                        session_id=session.id,
                        problem=problem,
                        user_answer=user_answer,
                        is_correct=True,
                        attempts_needed=attempt_number,
                        points_awarded=points,
                    )
                    break
                else:
                    # Wrong answer
                    if hint:
                        # Still have attempts left
                        display_incorrect(hint=hint)
                    else:
                        # Out of attempts
                        display_incorrect(correct_answer=correct_answer)

                        # Log the final failed attempt
                        container.game_service.log_problem_attempt(
                            session_id=session.id,
                            problem=problem,
                            user_answer=user_answer,
                            is_correct=False,
                            attempts_needed=settings.MAX_ATTEMPTS,
                            points_awarded=0,
                        )
                        break

        # Complete session
        summary = container.game_service.complete_session(
            session_id=session.id,
            problems_attempted=len(problems),
            problems_correct=problems_correct,
            total_points=total_points,
        )

        # Display summary
        display_session_summary(summary)

    except KeyboardInterrupt:
        # Handle Ctrl+C gracefully
        console.print()
        console.print("[yellow]Challenge interrupted.[/]")
        console.print()

    except Exception as e:
        # Handle unexpected errors
        display_error(f"An unexpected error occurred: {e}")

    finally:
        # Clean up
        if container is not None:
            container.close()
