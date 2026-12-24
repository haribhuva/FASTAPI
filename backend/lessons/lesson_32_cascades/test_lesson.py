"""These tests check the claims of lesson 32."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import Book, Loan, Review, make_engine
from lessons.lesson_32_cascades.step2_breaks import (
    BadBase,
    BadBook,
    BadLoan,
    BadReview,
)
from lessons.lesson_32_cascades.step3_better import count, remove_book


@pytest.fixture
def session(tmp_path: Path) -> Iterator[Session]:
    engine = make_engine(tmp_path / "library.db")
    with Session(engine) as session:
        session.add(Book(title="Emma", reviews=[Review(stars=5), Review(stars=4)]))
        session.add(Book(title="Dune", loans=[Loan(member="Asha")]))
        session.commit()
        yield session
    engine.dispose()


@pytest.fixture
def bad(tmp_path: Path) -> Iterator[Session]:
    engine = make_engine(tmp_path / "bad.db", BadBase)
    with Session(engine) as session:
        yield session
    engine.dispose()


def test_both_sides_of_a_link_follow_each_other() -> None:
    book = Book(title="Kim")
    loan = Loan(member="Ravi", book=book)
    assert book.loans == [loan]
    review = Review(stars=3)
    book.reviews.append(review)
    assert review.book is book


def test_reviews_go_with_the_book(session: Session) -> None:
    assert remove_book(session, 1)
    assert count(session, Review) == 0


def test_a_lent_book_stays(session: Session) -> None:
    assert not remove_book(session, 2)
    assert count(session, Loan) == 1
    assert session.get_one(Book, 2).title == "Dune"


def test_an_orphan_is_deleted(session: Session) -> None:
    emma = session.get_one(Book, 1)
    emma.reviews.remove(emma.reviews[0])
    session.commit()
    assert count(session, Review) == 1


def test_the_rules_hold_for_plain_sql_too(session: Session) -> None:
    session.execute(text("DELETE FROM books WHERE id = 1"))
    assert count(session, Review) == 0
    with pytest.raises(IntegrityError):
        session.execute(text("DELETE FROM books WHERE id = 2"))


def test_saying_nothing_cuts_the_link(bad: Session) -> None:
    bad.add(BadBook(title="Emma", reviews=[BadReview(stars=5)]))
    bad.commit()
    bad.delete(bad.get_one(BadBook, 1))
    with pytest.raises(IntegrityError, match="UPDATE reviews SET book_id"):
        bad.commit()


def test_a_careless_cascade_deletes_loans_silently(bad: Session) -> None:
    bad.add(BadBook(title="Dune", loans=[BadLoan(member="Asha")]))
    bad.commit()
    bad.delete(bad.get_one(BadBook, 1))
    bad.commit()
    assert count(bad, BadLoan) == 0
