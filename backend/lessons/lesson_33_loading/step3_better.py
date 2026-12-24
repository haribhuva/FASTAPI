"""Step 3: say in advance what you need, and forbid the rest."""

import tempfile

from sqlalchemy import select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import Session, joinedload, raiseload, selectinload

from lessons.lesson_33_loading.library import Book, Loan, listen, open_library
from lessons.lesson_33_loading.step2_breaks import NEWEST_LOANS


def list_loans(session: Session) -> list[str]:
    question = NEWEST_LOANS.options(joinedload(Loan.member), joinedload(Loan.book))
    loans = session.scalars(question).all()
    return [f"{loan.member.name} has {loan.book.title}" for loan in loans]


BOOKS_WITH_EVERYTHING = (
    select(Book)
    .where(Book.id <= 50)
    .options(selectinload(Book.reviews), selectinload(Book.loans))
)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)
        with Session(engine) as session:
            print("1. 100 loans:", len(list_loans(session)), "lines")
            print("   questions:", len(commands))

        commands.clear()
        with Session(engine) as session:
            books = session.scalars(BOOKS_WITH_EVERYTHING).all()
            print("2. 50 books with all reviews and loans:", len(books), "books")
            print("   questions:", len(commands))
            print("   reviews:", sum(len(book.reviews) for book in books))
            print("   questions afterwards:", len(commands))

        with Session(engine) as session:
            loan = session.scalars(NEWEST_LOANS.options(raiseload("*"))).first()
            try:
                print(loan.book.title)
            except InvalidRequestError as error:
                print("3.", error)
        engine.dispose()
