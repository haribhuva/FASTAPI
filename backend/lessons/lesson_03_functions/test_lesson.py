"""Proves the claims made in lesson 3."""

import subprocess
import sys
from pathlib import Path

import pytest

from lessons.lesson_03_functions import step1_works
from lessons.lesson_03_functions.step3_better import build_catalogue, late_fee

BOOKS = [{"isbn": "111", "title": "Dune"}, {"isbn": "222", "title": "Emma"}]


def test_three_days_late() -> None:
    assert late_fee(3) == 15


def test_a_book_returned_on_time_is_free() -> None:
    assert late_fee(0) == 0


def test_text_is_refused() -> None:
    with pytest.raises(TypeError):
        late_fee("3")


def test_negative_days_are_refused() -> None:
    with pytest.raises(ValueError):
        late_fee(-10)


def test_type_hints_do_not_stop_the_unsafe_version() -> None:
    assert step1_works.late_fee("3") == "33333"


def test_the_broken_program_shows_the_wrong_fees() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent / "step2_breaks.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "typed into a form: 33333" in result.stdout
    assert "-10 days: -50" in result.stdout


@pytest.mark.parametrize("isbn", ["111", "222", "999"])
def test_both_ways_find_the_same_book(isbn: str) -> None:
    catalogue = build_catalogue(BOOKS)
    assert catalogue.get(isbn) == step1_works.find_book(BOOKS, isbn)
