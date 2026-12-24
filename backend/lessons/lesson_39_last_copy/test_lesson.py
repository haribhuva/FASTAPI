"""These tests check the claims of lesson 39."""

import pytest
from sqlalchemy import Engine, text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Book, Lend, all_at_once, count, fill
from lessons.lesson_39_last_copy.step1_works import lend_simply
from lessons.lesson_39_last_copy.step3_better import WAYS, lend_with_lock


def test_one_after_the_other_the_simple_way_is_right(postgres: Engine) -> None:
    fill(postgres)
    with Session(postgres) as session:
        assert lend_simply(session, 1, 1) is True
        assert lend_simply(session, 1, 2) is False


def test_two_members_get_the_same_copy(postgres: Engine) -> None:
    # Two Sessions in a fixed order, so this fails every time and not only often.
    fill(postgres)
    with Session(postgres) as asha, Session(postgres) as ravi:
        # Keep the book in a variable. Otherwise Python throws it away (lesson 29).
        book = asha.get_one(Book, 1)
        assert book.copies == 1
        assert lend_simply(ravi, 1, 2)
        assert lend_simply(asha, 1, 1)
    assert count(postgres) == (0, 2)


@pytest.mark.parametrize("lend", WAYS.values(), ids=WAYS.keys())
@pytest.mark.parametrize("copies", [1, 3])
def test_no_copy_is_lent_twice(postgres: Engine, lend: Lend, copies: int) -> None:
    fill(postgres, copies)
    assert all_at_once(postgres, lend, members=8) == copies
    assert count(postgres) == (0, copies)


def test_the_lock_also_refreshes_a_book_on_the_desk(postgres: Engine) -> None:
    fill(postgres)
    with Session(postgres) as asha, Session(postgres) as ravi:
        book = asha.get_one(Book, 1)
        assert book.copies == 1
        assert lend_with_lock(ravi, 1, 2) is True
        assert lend_with_lock(asha, 1, 1) is False


def test_a_lock_stops_writers_but_not_readers(postgres: Engine) -> None:
    fill(postgres)
    with Session(postgres) as asha, Session(postgres) as ravi:
        asha.get_one(Book, 1, with_for_update=True)
        assert ravi.get_one(Book, 1).copies == 1
        ravi.execute(text("SET LOCAL lock_timeout = '200ms'"))
        with pytest.raises(OperationalError, match="lock timeout"):
            lend_with_lock(ravi, 1, 2)
