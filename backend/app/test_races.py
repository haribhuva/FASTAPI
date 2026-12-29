"""Many members at the same moment. These tests are worth most with PostgreSQL."""

import os
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier

import pytest
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.conftest import LIBRARIAN
from app.errors import LibraryError
from app.loans import NewLoan, bring_back, lend
from app.models import Book, Loan, Member

VISITORS = 8


@pytest.fixture
def members(new_session: sessionmaker[Session]) -> None:
    with new_session() as session:
        for n in range(1, VISITORS + 1):
            session.add(Member(name=f"Member {n}", email=f"{n}@example.com"))
        session.commit()


def all_at_once(
    new_session: sessionmaker[Session], visit: Callable[[Session, int], object]
) -> list[str]:
    """Let all visitors act at the same moment. Return "ok" or the error's code."""
    start = Barrier(VISITORS)

    def one(number: int) -> str:
        with new_session() as session:
            session.connection()  # connect first, so that all really start together
            start.wait()
            try:
                visit(session, number)
            except LibraryError as error:
                return error.code
            return "ok"

    with ThreadPoolExecutor(VISITORS) as pool:
        return list(pool.map(one, range(1, VISITORS + 1)))


def shelf(new_session: sessionmaker[Session]) -> tuple[int, int]:
    with new_session() as session:
        loans = session.scalar(select(func.count()).select_from(Loan))
        return session.get_one(Book, 1).copies, loans or 0


@pytest.mark.usefixtures("members")
def test_the_last_copy_is_lent_once(new_session: sessionmaker[Session]) -> None:
    def visit(session: Session, number: int) -> None:
        lend(NewLoan(book_id=1, member_id=number), session, date(2026, 3, 1), LIBRARIAN)

    answers = all_at_once(new_session, visit)
    assert sorted(answers) == ["no_copy_left"] * (VISITORS - 1) + ["ok"]
    assert shelf(new_session) == (0, 1)


@pytest.mark.usefixtures("members")
def test_one_loan_comes_back_once(new_session: sessionmaker[Session]) -> None:
    with new_session() as session:
        lend(NewLoan(book_id=1, member_id=1), session, date(2026, 3, 1), LIBRARIAN)
    answers = all_at_once(
        new_session, lambda session, number: bring_back(1, session, LIBRARIAN)
    )
    assert sorted(answers) == ["loan_not_found"] * (VISITORS - 1) + ["ok"]
    assert shelf(new_session) == (1, 0)


@pytest.mark.usefixtures("members")
def test_the_same_key_at_the_same_moment(new_session: sessionmaker[Session]) -> None:
    with new_session() as session:
        session.get_one(Book, 1).copies = VISITORS
        session.commit()
    loan_ids = []

    def visit(session: Session, number: int) -> None:
        wish = NewLoan(book_id=1, member_id=1)
        loan_ids.append(
            lend(wish, session, date(2026, 3, 1), LIBRARIAN, "one-single-wish").id
        )

    assert all_at_once(new_session, visit) == ["ok"] * VISITORS
    assert loan_ids == [1] * VISITORS
    assert shelf(new_session) == (VISITORS - 1, 1)


@pytest.mark.usefixtures("members")
@pytest.mark.skipif(
    os.environ.get("TEST_ON") != "postgres", reason="SQLite cannot lock one row"
)
def test_a_member_gets_a_book_once_even_when_in_a_hurry(
    new_session: sessionmaker[Session],
) -> None:
    with new_session() as session:
        session.get_one(Book, 1).copies = VISITORS
        session.commit()

    def visit(session: Session, number: int) -> None:
        lend(NewLoan(book_id=1, member_id=1), session, date(2026, 3, 1), LIBRARIAN)

    answers = all_at_once(new_session, visit)
    assert sorted(answers) == ["has_book_already"] * (VISITORS - 1) + ["ok"]
    assert shelf(new_session) == (VISITORS - 1, 1)
