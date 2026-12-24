"""These tests check the claims of lesson 40."""

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_38_isolation.step3_better import run_safely
from lessons.lesson_39_last_copy.library import Book, all_at_once, count, fill
from lessons.lesson_40_idempotency.step1_works import copies, make_two_books, move
from lessons.lesson_40_idempotency.step2_breaks import impatient_visitor, opposite_ways
from lessons.lesson_40_idempotency.step3_better import lend_once, opposite_ways_in_order


def test_one_of_two_is_stopped(postgres: Engine) -> None:
    with Session(postgres) as session:
        make_two_books(session)
        assert opposite_ways(postgres) == ["moved", "deadlock detected"]
        assert sum(copies(session)) == 100
        run_safely(lambda: Session(postgres), lambda s: move(s, 1, 2))


def test_with_an_order_nobody_is_stopped(postgres: Engine) -> None:
    with Session(postgres) as session:
        make_two_books(session)
        opposite_ways_in_order(postgres, times=30)
        assert copies(session) == [50, 50]


def test_asking_twice_lends_twice(postgres: Engine) -> None:
    fill(postgres, copies=5)
    impatient_visitor(postgres)
    assert count(postgres) == (3, 2)


def test_with_a_key_only_one_loan(postgres: Engine) -> None:
    fill(postgres, copies=5)

    def visit(session: Session, book_id: int, member_id: int) -> bool:
        return lend_once(session, "the-same-wish", book_id, 1)

    assert all_at_once(postgres, visit, members=8) == 8
    assert count(postgres) == (4, 1)


def test_a_no_is_not_remembered(postgres: Engine) -> None:
    fill(postgres, copies=0)
    with Session(postgres) as session:
        assert lend_once(session, "a-wish", 1, 1) is False
        session.get_one(Book, 1).copies = 1
        session.commit()
        assert lend_once(session, "a-wish", 1, 1) is True


def test_after_a_crash_the_key_is_free(postgres: Engine) -> None:
    fill(postgres, copies=5)
    with Session(postgres) as session:
        try:
            lend_once(session, "a-wish", 99, 1)  # there is no book 99
        except Exception:
            session.rollback()
        assert lend_once(session, "a-wish", 1, 1) is True
    assert count(postgres) == (4, 1)
