"""Step 3: three ways to lend the last copy only once."""

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import Book, Loan, all_at_once, count, fill


def lend_with_lock(session: Session, book_id: int, member_id: int) -> bool:
    """Pessimistic: lock the row, and then look."""
    # populate_existing: a book that is on the desk already may have an old number.
    book = session.get_one(Book, book_id, with_for_update=True, populate_existing=True)
    if book.copies == 0:
        return False
    book.copies -= 1
    session.add(Loan(book_id=book_id, member_id=member_id))
    session.commit()
    return True


def lend_with_check(session: Session, book_id: int, member_id: int) -> bool:
    """Optimistic: look without a lock, and save only if nothing has changed."""
    while True:
        copies = session.get_one(Book, book_id).copies
        if copies == 0:
            return False
        change = (
            update(Book)
            .where(Book.id == book_id, Book.copies == copies)
            .values(copies=copies - 1)
        )
        if session.execute(change).rowcount == 1:
            session.add(Loan(book_id=book_id, member_id=member_id))
            session.commit()
            return True
        session.rollback()  # Somebody was quicker. Look again.


def lend_in_one_step(session: Session, book_id: int, member_id: int) -> bool:
    """The database looks and subtracts in one command."""
    change = (
        update(Book)
        .where(Book.id == book_id, Book.copies > 0)
        .values(copies=Book.copies - 1)
    )
    if session.execute(change).rowcount == 0:
        return False
    session.add(Loan(book_id=book_id, member_id=member_id))
    session.commit()
    return True


WAYS = {
    "with a lock": lend_with_lock,
    "with a check": lend_with_check,
    "in one step": lend_in_one_step,
}

if __name__ == "__main__":
    for name, lend in WAYS.items():
        with practice_database(pool_size=10) as engine:
            fill(engine, copies=1)
            yes = all_at_once(engine, lend, members=10)
            print(f"{name:13} heard yes: {yes}, copies and loans: {count(engine)}")
