"""These tests check the claims of lesson 24. They run pytest inside pytest."""

import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from lessons.lesson_24_testing.try_mistakes import (
    FILES,
    MISTAKES,
    noticed_by,
    planted,
)

BACKEND = Path(__file__).parents[2]


def run_pytest(file: str, *extra: str) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"]
    path = f"lessons/lesson_24_testing/{file}"
    return subprocess.run(
        [*command, path, *extra],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        timeout=60,
    )


@pytest.mark.parametrize(
    ("file", "passed"),
    [("step1_works.py", 6), ("step2_breaks.py", 4), ("step3_better.py", 7)],
)
def test_all_three_files_are_green(file: str, passed: int) -> None:
    result = run_pytest(file)
    assert result.returncode == 0
    assert f"{passed} passed" in result.stdout


def test_one_bad_test_cannot_run_alone() -> None:
    result = run_pytest("step2_breaks.py", "-k", "book_is_late")
    assert result.returncode == 1
    assert "This book is not lent" in result.stdout


def test_only_the_better_noticed_by_every_mistake() -> None:
    def try_one(title: str) -> list[bool]:
        with planted(*MISTAKES[title]) as copy:
            return [noticed_by(copy, test_file) for test_file in FILES.values()]

    with ThreadPoolExecutor(max_workers=4) as pool:
        seen = dict(zip(MISTAKES, pool.map(try_one, MISTAKES), strict=True))
    assert seen == {
        "one free day too many": [True, True],
        "the highest fee is forgotten": [False, True],
        "six cents, not five": [True, True],
        "a missing loan is not checked": [False, True],
    }
