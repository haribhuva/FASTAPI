"""Step 2: DO NOT USE IN PRODUCTION. The rule was copied, and one copy is old."""

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import Book, Loan, make_library


def lend_at_night(engine: Engine, wishes: list[tuple[int, int]]) -> int:
    """A night job lends reserved books. It cannot call the route, so it was copied.

    That was before the library had the rule "at most two loans".
    """
    lent = 0
    with Session(engine) as db:
        for book_id, member_id in wishes:
            book = db.get(Book, book_id)
            if book is not None and book.copies > 0:
                book.copies -= 1
                db.add(Loan(book_id=book_id, member_id=member_id))
                lent += 1
        db.commit()
    return lent


if __name__ == "__main__":
    engine = make_library()
    lend_at_night(engine, [(1, 7), (2, 7), (3, 7)])
    with Session(engine) as db:
        loans = db.scalar(select(func.count()).where(Loan.member_id == 7))
    print("loans of member 7, at most 2 are allowed:", loans)
