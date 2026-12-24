"""Step 3: reviews go with the book, and a lent book cannot be deleted."""

import tempfile
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import Book, Loan, Review, make_engine


def count(session: Session, model: type) -> int:
    return session.scalars(select(func.count()).select_from(model)).one()


def remove_book(session: Session, book_id: int) -> bool:
    """Delete a book with its reviews. Return False if somebody has it."""
    session.delete(session.get_one(Book, book_id))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        return False
    return True


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        with Session(engine) as session:
            stars = [Review(stars=5), Review(stars=4)]
            session.add(Book(title="Emma", reviews=stars))
            session.add(Book(title="Dune", loans=[Loan(member="Asha")]))
            session.commit()

            emma = session.get_one(Book, 1)
            emma.reviews.remove(emma.reviews[1])
            session.commit()
            print("after taking one review out:", count(session, Review))

            print("remove Emma:", remove_book(session, 1))
            print("reviews left:", count(session, Review))
            print("remove Dune:", remove_book(session, 2))
            print("loans left:", count(session, Loan))
        engine.dispose()
