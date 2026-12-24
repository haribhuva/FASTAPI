"""Fixtures for all tests of the app. pytest reads this file by itself."""

from collections.abc import Iterator

import pytest

from app.books import BOOKS
from app.members import MEMBERS


@pytest.fixture(autouse=True)
def keep_the_shelves_tidy() -> Iterator[None]:
    """Put everything back after each test, so that tests cannot disturb each other."""
    books = dict(BOOKS)
    members = dict(MEMBERS)
    yield
    BOOKS.clear()
    BOOKS.update(books)
    MEMBERS.clear()
    MEMBERS.update(members)
