"""Step 3: ask the database for the answer, and give each job its own session."""

import tempfile
from pathlib import Path

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_28_core_orm.models import Base, Book, Loan, make_engine
from lessons.lesson_28_core_orm.step2_breaks import add_many_books


def count_copies(session: Session) -> int:
    return session.scalars(select(func.sum(Book.copies))).one()


def lend(new_session: sessionmaker[Session], book_id: int, member: str) -> None:
    with new_session.begin() as session:
        session.add(Loan(book_id=book_id, member=member))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        Base.metadata.create_all(engine)
        new_session = sessionmaker(engine)

        with new_session() as session:
            add_many_books(session)
        with new_session() as session:
            print("copies:", count_copies(session))

        for book_id, member in ((999_999, "Asha"), (1, "Ravi")):
            try:
                lend(new_session, book_id, member)
                print(member, "has the book")
            except IntegrityError as error:
                print(member, "has no book:", error.orig)
        engine.dispose()
