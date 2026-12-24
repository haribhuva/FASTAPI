"""Step 2: DO NOT USE IN PRODUCTION. The table changes, and the objects do not."""

import tempfile

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_34_bulk.library import open_library


def move_copies_badly(session: Session) -> tuple[int, int, int]:
    """Set all books to 10 copies. Then add one to book 1, from an old object."""
    book = session.get_one(Book, 1)
    all_ten = update(Book).values(copies=10)
    session.execute(all_ten, execution_options={"synchronize_session": False})
    seen = book.copies
    in_table = session.scalars(select(Book.copies).where(Book.id == 1)).one()
    book.copies += 1  # The mistake: this uses the old number.
    session.commit()
    return seen, in_table, book.copies


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder, 100)
        with Session(engine) as session:
            seen, in_table, saved = move_copies_badly(session)
            print("in the table:", in_table)
            print("in our object:", seen)
            print("after 'one more':", saved)
        engine.dispose()
