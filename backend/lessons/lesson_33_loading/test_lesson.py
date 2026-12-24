"""These tests check the claims of lesson 33."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine, select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session, raiseload, selectinload

from lessons.lesson_33_loading import step2_breaks, step3_better
from lessons.lesson_33_loading.library import Book, Loan, listen, open_library


@pytest.fixture(scope="module")
def engine(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Engine]:
    """One library for all tests here, because no test changes it."""
    engine = open_library(tmp_path_factory.mktemp("library"))
    yield engine
    engine.dispose()


def test_both_lists_are_equal_but_not_the_questions(engine: Engine) -> None:
    commands = listen(engine)
    with Session(engine) as session:
        badly = step2_breaks.list_loans_badly(session)
    assert len(commands) == 201
    commands.clear()
    with Session(engine) as session:
        assert step3_better.list_loans(session) == badly
    assert len(commands) == 1


def test_two_joined_lists_multiply(engine: Engine) -> None:
    with engine.connect() as connection:
        rows = connection.execute(step2_breaks.BOOKS_WITH_EVERYTHING).all()
    assert len(rows) == 50 * 10 * 10


def test_select_in_needs_one_question_for_each_list(engine: Engine) -> None:
    commands = listen(engine)
    with Session(engine) as session:
        books = session.scalars(step3_better.BOOKS_WITH_EVERYTHING).all()
        assert sum(len(book.reviews) + len(book.loans) for book in books) == 1_000
    assert len(commands) == 3
    assert "IN (" in commands[1]


def test_raiseload_forbids_lazy_loading(engine: Engine) -> None:
    with Session(engine) as session:
        loan = session.scalars(select(Loan).options(raiseload("*")).limit(1)).one()
        with pytest.raises(InvalidRequestError):
            print(loan.book)


def test_the_easy_exercise(engine: Engine) -> None:
    twenty = select(Book).where(Book.id <= 20)
    with_reviews = twenty.options(selectinload(Book.reviews))
    commands = listen(engine)
    for question, touch, expected in (
        (twenty, [], 1),
        (twenty, ["reviews"], 21),
        (with_reviews, ["reviews"], 2),
        (with_reviews, ["reviews", "loans"], 22),
    ):
        commands.clear()
        with Session(engine) as session:
            for book in session.scalars(question).all():
                for name in touch:
                    len(getattr(book, name))
        assert len(commands) == expected
