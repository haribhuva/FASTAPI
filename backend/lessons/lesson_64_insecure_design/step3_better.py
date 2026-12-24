"""Step 3: the rules that somebody wrote down before the code."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from lessons.lesson_64_insecure_design import step1_works
from lessons.lesson_64_insecure_design.library import (
    Loan,
    Member,
    RefusedError,
    in_memory,
)
from lessons.lesson_64_insecure_design.step2_breaks import borrow_everything

MOST_LOANS = 5


def lend(session: Session, book_id: int, member_id: int) -> None:
    # Lock the member. Otherwise two requests could both count four loans (lesson 39).
    session.execute(select(Member).where(Member.id == member_id).with_for_update())
    mine = select(func.count()).select_from(Loan).where(Loan.member_id == member_id)
    if session.scalar(mine) >= MOST_LOANS:
        raise RefusedError("this member has 5 books already")
    if session.scalar(mine.where(Loan.book_id == book_id)) > 0:
        raise RefusedError("this member has this book already")
    step1_works.lend(session, book_id, member_id)


if __name__ == "__main__":
    with Session(in_memory()) as session:
        print("Eve has", borrow_everything(session, lend), "books")
        lend(session, book_id=1, member_id=2)
        print("Asha has the book")
