"""Step 2: DO NOT USE IN PRODUCTION. Too many questions, and too many rows."""

import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from lessons.lesson_33_loading.library import Book, Loan, listen, open_library

NEWEST_LOANS = select(Loan).order_by(Loan.id.desc()).limit(100)


def list_loans_badly(session: Session) -> list[str]:
    loans = session.scalars(NEWEST_LOANS).all()
    return [f"{loan.member.name} has {loan.book.title}" for loan in loans]


# The mistake: two lists in one join. Each review meets each loan.
BOOKS_WITH_EVERYTHING = (
    select(Book)
    .where(Book.id <= 50)
    .options(joinedload(Book.reviews), joinedload(Book.loans))
)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)
        with Session(engine) as session:
            print("1. 100 loans:", len(list_loans_badly(session)), "lines")
            print("   questions:", len(commands))

        commands.clear()
        with Session(engine) as session:
            books = session.scalars(BOOKS_WITH_EVERYTHING).unique().all()
            print("2. 50 books with all reviews and loans:", len(books), "books")
            print("   questions:", len(commands))
        with engine.connect() as connection:
            rows = connection.execute(BOOKS_WITH_EVERYTHING).all()
            print("   rows from the database:", len(rows))
        engine.dispose()
