"""Checks the claims made in lesson 1. Lesson 3 explains how tests work."""

import subprocess
import sys
from pathlib import Path

import pytest

from lessons.lesson_01_toolbox.step3_better import count_pages

LESSON = Path(__file__).parent


def run(file_name: str, *python_options: str) -> subprocess.CompletedProcess[str]:
    # A separate process shows exactly what a student sees in the terminal.
    return subprocess.run(
        [sys.executable, *python_options, str(LESSON / file_name)],
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_step1_uses_the_project_environment() -> None:
    result = run("step1_works.py")
    assert result.returncode == 0
    assert ".venv" in result.stdout
    assert "FastAPI version: 0.168.4" in result.stdout


def test_step1_fails_without_the_project_packages() -> None:
    # -S hides installed packages, like a Python that never had FastAPI.
    result = run("step1_works.py", "-S")
    assert result.returncode == 1
    last_line = result.stderr.strip().splitlines()[-1]
    assert last_line == "ModuleNotFoundError: No module named 'fastapi'"


def test_step2_names_the_problem_on_the_last_line() -> None:
    result = run("step2_breaks.py")
    assert result.returncode == 1
    last_line = result.stderr.strip().splitlines()[-1]
    assert last_line.startswith("ValueError:")
    assert "'three hundred'" in last_line
    assert "line 15" in result.stderr
    assert "line 7" in result.stderr


def test_step3_tells_staff_which_book_to_correct() -> None:
    result = run("step3_better.py")
    assert result.returncode == 0
    assert "Book 3: 'three hundred'" in result.stdout


def test_count_pages_adds_good_values() -> None:
    assert count_pages(["310", "288"]) == 598


def test_count_pages_refuses_bad_values() -> None:
    with pytest.raises(ValueError, match="Book 2"):
        count_pages(["310", "unknown"])
