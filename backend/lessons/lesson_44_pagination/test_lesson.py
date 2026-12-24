"""These tests check the claims of lesson 44, with fewer books."""

import base64
from collections.abc import Iterator

import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_41_indexes.library import explain
from lessons.lesson_44_pagination.library import Book, fill
from lessons.lesson_44_pagination.step1_works import page_by_number
from lessons.lesson_44_pagination.step2_breaks import DEEP, read_two_pages
from lessons.lesson_44_pagination.step3_better import (
    BadCursorError,
    make_cursor,
    page_after,
    read_cursor,
)


@pytest.fixture
def session(postgres: Engine) -> Iterator[Session]:
    fill(postgres, books=1_000)
    with Session(postgres) as session:
        yield session


def test_offset_reads_all_that_it_skips(session: Session, postgres: Engine) -> None:
    report = "\n".join(explain(postgres, DEEP.format(900)))
    assert "rows=920 " in report


def test_with_offset_a_book_comes_twice(session: Session) -> None:
    assert read_two_pages(session) == ([1, 2, 3], [3, 4, 5])


def test_with_a_cursor_every_book_comes_once(session: Session) -> None:
    seen, cursor = [], None
    while True:
        page, cursor = page_after(session, cursor, size=30)
        seen += [book.id for book in page]
        session.add(Book(title="A new book"))  # somebody disturbs us all the time
        session.commit()
        if cursor is None:
            break
    assert seen == list(range(1, 1_001))


def test_both_ways_show_the_same_page(session: Session) -> None:
    last = page_by_number(session, 7)[-1]
    page, _ = page_after(session, make_cursor(last.title, last.id))
    assert page == page_by_number(session, 8)


def test_the_last_page_knows_that_it_is_the_last(session: Session) -> None:
    page, cursor = page_after(session, make_cursor("Book 000249", 998), size=2)
    assert ([book.id for book in page], cursor) == ([999, 1_000], None)


@pytest.mark.parametrize("cursor", ["", "hello", "ü", "x" * 5_000])
def test_a_broken_cursor_is_refused(cursor: str) -> None:
    with pytest.raises(BadCursorError):
        read_cursor(cursor)


@pytest.mark.parametrize(
    "content",
    [
        "12",
        '["Book"]',
        '["Book", "7"]',
        '["Book", true]',
        '["Book", 0]',
        '["Book", 1099511627776]',
        '["a\\u0000", 1]',
        '["\\ud800", 1]',
        "[7, 7]",
    ],
)
def test_a_forged_cursor_is_refused(content: str) -> None:
    forged = base64.urlsafe_b64encode(content.encode()).decode()
    with pytest.raises(BadCursorError):
        read_cursor(forged)
