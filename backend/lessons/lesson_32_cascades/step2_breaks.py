"""Step 2: DO NOT USE IN PRODUCTION. Two bad ways to delete a book."""

import tempfile
from pathlib import Path

from sqlalchemy import ForeignKey, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
)

from lessons.lesson_32_cascades.library import make_engine


class BadBase(DeclarativeBase):
    pass


class BadBook(BadBase):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    # The mistake: nobody said what should happen to the reviews.
    reviews: Mapped[list[BadReview]] = relationship()
    # The mistake: the loans disappear together with the book.
    loans: Mapped[list[BadLoan]] = relationship(cascade="all, delete-orphan")


class BadReview(BadBase):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    stars: Mapped[int]


class BadLoan(BadBase):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member: Mapped[str]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db", BadBase)
        with Session(engine) as session:
            session.add(BadBook(title="Emma", reviews=[BadReview(stars=5)]))
            session.add(BadBook(title="Dune", loans=[BadLoan(member="Asha")]))
            session.commit()

            print("1. delete Emma, which has a review")
            session.delete(session.get(BadBook, 1))
            try:
                session.commit()
            except IntegrityError as error:
                print("  ", error.orig)
                print("  ", error.statement)
                session.rollback()

            print("2. delete Dune, which Asha has at home")
            session.delete(session.get(BadBook, 2))
            session.commit()
            loans = select(func.count()).select_from(BadLoan)
            print("   done. Loans left:", session.scalars(loans).one())
        engine.dispose()
