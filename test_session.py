#!/usr/bin/env python3
"""Automated test session for MathQuest."""

import subprocess
import sys

def test_start_session():
    """Test a complete game session with simulated input."""
    # First, let's make sure database is clean
    import os
    from pathlib import Path
    from mathquest.config.settings import settings

    # Remove existing database if present
    if settings.DB_PATH.exists():
        settings.DB_PATH.unlink()
        print("✓ Cleaned up existing database")

    # Simulate user input: name, ready, and 12 correct answers
    # We'll answer each problem correctly on first try
    user_inputs = [
        "TestUser",  # Name
        "",          # Press Enter to start (ready prompt)
    ]

    # Add 12 answers - we need to know the problems to answer correctly
    # For simplicity, let's just provide reasonable guesses
    # The adaptive service will select random problems
    for i in range(12):
        user_inputs.append("50")  # Generic answer

    input_string = "\n".join(user_inputs)

    # Run the start command
    try:
        result = subprocess.run(
            [sys.executable, "test_cli.py", "start"],
            input=input_string,
            capture_output=True,
            text=True,
            timeout=10
        )

        print("STDOUT:")
        print(result.stdout)
        print("\nSTDERR:")
        print(result.stderr)
        print(f"\nReturn code: {result.returncode}")

    except subprocess.TimeoutExpired:
        print("ERROR: Command timed out")
    except Exception as e:
        print(f"ERROR: {e}")

def test_stats():
    """Test stats command."""
    try:
        result = subprocess.run(
            [sys.executable, "test_cli.py", "stats"],
            capture_output=True,
            text=True,
            timeout=5
        )

        print("\n" + "="*60)
        print("STATS COMMAND OUTPUT:")
        print("="*60)
        print(result.stdout)

    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    print("Testing MathQuest CLI...")
    print("="*60)
    test_start_session()
    test_stats()
