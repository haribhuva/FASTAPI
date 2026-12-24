"""Step 1: the simple way to lend. It is right as long as members come one by one."""

from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import Book, Loan, count, fill


def lend_simply(session: Session, book_id: int, member_id: int) -> bool:
    book = session.get_one(Book, book_id)
    if book.copies == 0:
        return False
    book.copies -= 1
    session.add(Loan(book_id=book_id, member_id=member_id))
    session.commit()
    return True


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        with Session(engine) as session:
            print("Asha:", lend_simply(session, 1, 1))
        with Session(engine) as session:
            print("Ravi:", lend_simply(session, 1, 2))
        print("copies and loans:", count(engine))
