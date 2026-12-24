"""Step 3: finish the object first, commit once, and read before you leave."""

import tempfile

from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library


def add_once(session: Session, title: str, author: str) -> Book | None:
    """Ask first. Only then make the book, complete."""
    question = select(func.count()).select_from(Book).where(Book.title == title)
    if session.scalars(question).one() > 0:
        return None
    book = Book(title=title, author=author)
    session.add(book)
    session.flush()  # we need the number now, but the job is not finished yet
    return book


def add_copy_to_all(session: Session, books: list[Book]) -> list[str]:
    for book in books:
        book.copies += 1
    titles = [book.title for book in books]
    session.commit()
    return titles


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        with Session(engine) as session:
            print("new book:", add_once(session, "Kim", "Rudyard Kipling").id)
            print("again:", add_once(session, "Kim", "Rudyard Kipling"))
            session.commit()

        new_session = sessionmaker(engine, expire_on_commit=False)
        with new_session() as session:
            dune = session.get(Book, 1)
            dune.copies = 3
            session.commit()
        print("after the end:", dune.title, dune.copies)

        with Session(engine) as session:
            session.add_all(Book(title=f"Book {n}", author="A") for n in range(47))
            session.commit()
            books = list(session.scalars(select(Book)))
            commands = listen(engine)
            add_copy_to_all(session, books)
            print("books:", len(books), "commands:", len(commands))
        engine.dispose()
