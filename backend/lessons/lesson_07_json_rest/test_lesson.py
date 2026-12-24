"""Proves the claims made in lesson 7."""

import json
import subprocess
import sys
from http import HTTPStatus
from pathlib import Path

import pytest

from lessons.lesson_07_json_rest.step3_better import get_book


def test_a_title_with_quotes_survives_the_journey() -> None:
    status, body = get_book(1)
    assert status == 200
    assert json.loads(body)["title"] == 'The "Little" Prince'
    assert '\\"Little\\"' in body


def test_a_missing_book_is_reported_honestly() -> None:
    status, body = get_book(99)
    assert status == 404
    assert json.loads(body) == {"detail": "Book not found"}


def test_the_broken_version_misleads_the_client() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent / "step2_breaks.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "The client cannot read it" in result.stdout
    assert "Book 99: 200" in result.stdout


def test_python_and_json_use_different_words() -> None:
    assert json.dumps([True, False, None]) == "[true, false, null]"


def test_json_has_no_type_for_dates() -> None:
    from datetime import date

    with pytest.raises(TypeError):
        json.dumps(date(2026, 12, 24))


@pytest.mark.parametrize(
    ("code", "name"),
    [
        (200, "OK"),
        (201, "Created"),
        (204, "No Content"),
        (401, "Unauthorized"),
        (403, "Forbidden"),
        (404, "Not Found"),
        (409, "Conflict"),
        (422, "Unprocessable Content"),
        (500, "Internal Server Error"),
    ],
)
def test_the_names_in_the_table_are_right(code: int, name: str) -> None:
    assert HTTPStatus(code).phrase == name
