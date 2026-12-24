"""Proves the claims made in lesson 12."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

LESSON = Path(__file__).parent
KEY = "not-a-real-key-1234567890"


def run(
    file_name: str, folder: Path, **settings: str
) -> subprocess.CompletedProcess[str]:
    # An empty folder and only our own settings make the result the same everywhere.
    outside = {k: v for k, v in os.environ.items() if not k.startswith("LIBRARY_")}
    return subprocess.run(
        [sys.executable, str(LESSON / file_name)],
        cwd=folder,
        env=outside | settings,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_settings_come_from_outside_and_secrets_are_hidden(tmp_path: Path) -> None:
    result = run(
        "step1_works.py",
        tmp_path,
        LIBRARY_MAIL_PASSWORD="not-a-real-password",
        LIBRARY_MAX_BOOKS_PER_PAGE="20",
    )
    assert "Books per page: 20" in result.stdout
    assert "Mail password: **********" in result.stdout


def test_a_missing_secret_stops_the_program(tmp_path: Path) -> None:
    result = run("step1_works.py", tmp_path)
    assert result.returncode == 1
    assert "mail_password\n  Field required" in result.stderr


def test_the_broken_version_treats_false_as_true(tmp_path: Path) -> None:
    result = run("step2_breaks.py", tmp_path, LIBRARY_DEBUG="False")
    assert "Debug is ON" in result.stdout
    assert "The app has started" in result.stdout
    assert "'NoneType' object is not subscriptable" in result.stderr


def test_the_better_version_understands_false(tmp_path: Path) -> None:
    result = run(
        "step3_better.py", tmp_path, LIBRARY_DEBUG="False", LIBRARY_API_KEY=KEY
    )
    assert "debug=False" in result.stdout
    assert KEY not in result.stdout


def test_all_bad_settings_are_reported_before_the_start(tmp_path: Path) -> None:
    result = run(
        "step3_better.py",
        tmp_path,
        LIBRARY_DEBUG="maybe",
        LIBRARY_ENVIRONMENT="prod",
        LIBRARY_MAX_BOOKS_PER_PAGE="0",
    )
    assert "4 validation errors" in result.stderr
    assert "The app has started" not in result.stdout


def test_a_refused_secret_is_not_printed(tmp_path: Path) -> None:
    result = run("step3_better.py", tmp_path, LIBRARY_API_KEY="short-secret")
    assert result.returncode == 1
    assert "short-secret" not in result.stderr + result.stdout


@pytest.mark.parametrize(
    ("terminal", "expected"), [({}, 50), ({"LIBRARY_MAX_BOOKS_PER_PAGE": "30"}, 30)]
)
def test_the_terminal_wins_over_the_file(
    tmp_path: Path, terminal: dict[str, str], expected: int
) -> None:
    (tmp_path / ".env").write_text(
        f"LIBRARY_API_KEY={KEY}\nLIBRARY_MAX_BOOKS_PER_PAGE=50\n"
    )
    result = run("step3_better.py", tmp_path, **terminal)
    assert f"max_books_per_page={expected}" in result.stdout


def test_an_unknown_name_in_the_file_is_refused(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text(f"LIBRARY_API_KEY={KEY}\nLIBRARY_DEBGU=true\n")
    assert run("step3_better.py", tmp_path).returncode == 1
