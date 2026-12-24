"""Step 2: DO NOT USE IN PRODUCTION. Eve follows every rule, and empties the shelf."""

from sqlalchemy.orm import Session

from lessons.lesson_64_insecure_design.library import RefusedError, in_memory
from lessons.lesson_64_insecure_design.step1_works import lend


def borrow_everything(session: Session, lend) -> int:  # noqa: ANN001
    """Eve is a normal member with a normal login. She only does it often."""
    count = 0
    for book_id in [1] * 40 + list(range(2, 12)):
        try:
            lend(session, book_id=book_id, member_id=1)
            count += 1
        except RefusedError:
            session.rollback()
    return count


if __name__ == "__main__":
    with Session(in_memory()) as session:
        print("Eve has", borrow_everything(session, lend), "books")
        try:
            lend(session, book_id=1, member_id=2)
        except RefusedError as error:
            print("Asha:", error)
