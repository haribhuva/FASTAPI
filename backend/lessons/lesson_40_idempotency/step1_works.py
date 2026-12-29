"""Step 1: move a copy from one book to another, inside one transaction."""

from collections.abc import Callable

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import Base, Book


def make_two_books(session: Session) -> None:
    Base.metadata.create_all(session.get_bind())
    session.add_all([Book(title="Dune", copies=50), Book(title="Emma", copies=50)])
    session.commit()


def move(
    session: Session, source: int, target: int, pause: Callable[[], None] = lambda: None
) -> None:
    """Correct a mistake: this copy belongs to another book."""
    lock = {"with_for_update": True, "populate_existing": True}
    session.get_one(Book, source, **lock).copies -= 1
    session.flush()
    pause()  # here, others may come in between
    session.get_one(Book, target, **lock).copies += 1
    session.commit()


def copies(session: Session) -> list[int]:
    return [book.copies for book in session.scalars(select(Book).order_by(Book.id))]


if __name__ == "__main__":
    with practice_database() as engine, Session(engine) as session:
        make_two_books(session)
        move(session, 1, 2)
        print("Dune and Emma:", copies(session))
