"""Step 1: lending without any mistake in the code."""

from sqlalchemy import update
from sqlalchemy.orm import Session

from lessons.lesson_64_insecure_design.library import (
    Book,
    Loan,
    RefusedError,
    in_memory,
)


def lend(session: Session, book_id: int, member_id: int) -> None:
    """Safe if two ask at the same moment (lesson 39), and never below zero."""
    take = (
        update(Book)
        .where(Book.id == book_id, Book.copies > 0)
        .values(copies=Book.copies - 1)
    )
    if session.execute(take).rowcount == 0:
        raise RefusedError("no copy left")
    session.add(Loan(book_id=book_id, member_id=member_id))
    session.commit()


if __name__ == "__main__":
    with Session(in_memory()) as session:
        lend(session, book_id=1, member_id=2)
        print("Asha has the book. Copies left:", session.get_one(Book, 1).copies)
