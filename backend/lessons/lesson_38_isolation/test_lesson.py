"""These tests check the claims of lesson 38."""

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.exc import DBAPIError, IntegrityError
from sqlalchemy.orm import Session

from lessons.lesson_38_isolation.library import Book, fill, open_session
from lessons.lesson_38_isolation.step1_works import watch
from lessons.lesson_38_isolation.step2_breaks import ON_DUTY, both_go_home, report
from lessons.lesson_38_isolation.step3_better import must_try_again, run_safely


def test_unfinished_work_is_invisible(postgres: Engine) -> None:
    fill(postgres)
    assert watch(postgres) == [5, 5]


@pytest.mark.parametrize(
    ("level", "seen"),
    [
        ("READ COMMITTED", (5, 7)),
        ("REPEATABLE READ", (5, 5)),
        ("SERIALIZABLE", (5, 5)),
    ],
)
def test_a_report_needs_one_picture(
    postgres: Engine, level: str, seen: tuple[int, int]
) -> None:
    fill(postgres)
    assert report(postgres, level) == seen


@pytest.mark.parametrize("level", ["READ COMMITTED", "REPEATABLE READ"])
def test_both_go_home(postgres: Engine, level: str) -> None:
    fill(postgres)
    assert both_go_home(postgres, level) == 0


def test_serializable_stops_one_of_them(postgres: Engine) -> None:
    fill(postgres)
    with pytest.raises(DBAPIError) as caught:
        both_go_home(postgres, "SERIALIZABLE")
    assert must_try_again(caught.value)
    with Session(postgres) as session:
        assert session.scalar(ON_DUTY) == 1


def test_a_lost_change_is_refused_with_repeatable_read(postgres: Engine) -> None:
    fill(postgres)
    tries = []

    def add_copy(session: Session) -> None:
        tries.append(1)
        book = session.get_one(Book, 1)
        if len(tries) == 1:
            with Session(postgres) as other:
                other.get_one(Book, 1).copies += 1
                other.commit()
        book.copies += 1

    run_safely(lambda: open_session(postgres, "REPEATABLE READ"), add_copy)
    with Session(postgres) as session:
        assert session.scalar(select(Book.copies).where(Book.id == 1)) == 4
    assert len(tries) == 2


def test_other_errors_are_not_repeated(postgres: Engine) -> None:
    fill(postgres)
    tries = []

    def add_twice(session: Session) -> None:
        tries.append(1)
        session.add(Book(id=1, title="Emma", copies=1))

    with pytest.raises(IntegrityError):
        run_safely(lambda: Session(postgres), add_twice)
    assert len(tries) == 1
