"""Step 2: DO NOT USE IN PRODUCTION. The wrong tool, and one session for everybody."""

import tempfile
import time
from pathlib import Path

from sqlalchemy import insert, select
from sqlalchemy.exc import IntegrityError, PendingRollbackError
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, Loan, make_engine

NUMBER_OF_BOOKS = 100_000


def add_many_books(session: Session) -> None:
    books = [
        {"title": f"Book {n}", "author": f"Author {n % 500}", "copies": n % 5}
        for n in range(NUMBER_OF_BOOKS)
    ]
    session.execute(insert(Book), books)
    session.commit()


def count_copies_badly(session: Session) -> int:
    # The mistake: 100,000 objects are made, only to add up one number.
    return sum(book.copies for book in session.scalars(select(Book)))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            add_many_books(session)

        print("1. objects for a question about numbers")
        with Session(engine) as session:
            start = time.perf_counter()
            copies = count_copies_badly(session)
            print(f"   {copies} copies, {time.perf_counter() - start:.2f} s")

        print("2. one session for all visitors")
        everybody = Session(engine)
        everybody.add(Loan(book_id=999_999, member="Asha"))
        try:
            everybody.commit()
        except IntegrityError as error:
            print("   Asha:", error.orig)
        try:
            print("   Ravi:", everybody.get(Book, 1).title)
        except PendingRollbackError as error:
            print("   Ravi:", str(error).split(".")[0])
        everybody.close()
        engine.dispose()
