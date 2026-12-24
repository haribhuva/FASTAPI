"""Checks the claims made in lesson 2. Lesson 3 explains how tests work."""

import subprocess
import sys
from pathlib import Path

LESSON = Path(__file__).parent
PROJECT = LESSON.parent.parent


def run(file_name: str) -> str:
    result = subprocess.run(
        [sys.executable, str(LESSON / file_name)],
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    return result.stdout


def test_step1_brings_the_spoiled_file_back() -> None:
    output = run("step1_works.py")
    assert "The file was spoiled: oops" in output
    assert "The file is back:\nDune\nEmma" in output


def test_step2_deleted_password_is_still_in_history() -> None:
    output = run("step2_breaks.py")
    assert "still in the folder? False" in output
    assert "PASSWORD=not-a-real-password" in output


def test_step3_password_never_enters_the_commit() -> None:
    output = run("step3_better.py")
    files_in_commit = output.split("--name-only HEAD\n")[-1].split()
    assert files_in_commit == [".gitignore", "books.txt"]


def test_our_real_project_does_not_store_env_files() -> None:
    result = subprocess.run(
        ["git", "ls-files", "--", ".env", ".env.*"],
        cwd=PROJECT,
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.split() == [".env.example"]


def test_practice_folder_is_ignored() -> None:
    result = subprocess.run(
        ["git", "check-ignore", "--quiet", "practice/git/books.txt"], cwd=PROJECT
    )
    assert result.returncode == 0
