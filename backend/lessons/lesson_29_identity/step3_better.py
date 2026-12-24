"""Step 3: read again when it matters, and change things only on the desk."""

import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import open_library


def set_copies(new_session: sessionmaker[Session], book_id: int, copies: int) -> bool:
    """Take the number and the new value, not an old object from somewhere else."""
    with new_session.begin() as session:
        book = session.get(Book, book_id)
        if book is None:
            return False
        book.copies = copies
        return True


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        new_session = sessionmaker(engine)

        with new_session() as asha:
            emma = asha.get(Book, 2)
            set_copies(new_session, 2, 0)
            print("old copy:", emma.copies)
            asha.refresh(emma)
            print("after refresh:", emma.copies)

            set_copies(new_session, 2, 7)
            question = select(Book).order_by(Book.id)
            again = question.execution_options(populate_existing=True)
            print("all books again:", [b.copies for b in asha.scalars(again)])

        print("changed:", set_copies(new_session, 1, 99))
        with new_session() as session:
            print("saved copies:", session.get(Book, 1).copies)
        engine.dispose()
