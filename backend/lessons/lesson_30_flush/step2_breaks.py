"""Step 2: DO NOT USE IN PRODUCTION. Three surprises about time."""

import tempfile

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import DetachedInstanceError

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library


def add_badly(session: Session, title: str, author: str) -> Book:
    book = Book(title=title)  # the author is still missing
    session.add(book)
    question = select(func.count()).select_from(Book).where(Book.title == title)
    if session.scalars(question).one() == 0:
        book.author = author
    return book


def add_copy_to_all_badly(session: Session, books: list[Book]) -> list[str]:
    titles = []
    for book in books:
        book.copies += 1
        session.commit()  # The mistake: a commit for each book
        titles.append(book.title)  # and now the title must be read again
    return titles


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)

        print("1. a question sends an unfinished book")
        with Session(engine) as session:
            try:
                add_badly(session, "Kim", "Rudyard Kipling")
            except IntegrityError as error:
                print("  ", error.orig)

        print("2. reading after the commit and the end of the session")
        with Session(engine) as session:
            dune = session.get(Book, 1)
            dune.copies = 3
            session.commit()
        try:
            print("  ", dune.title)
        except DetachedInstanceError as error:
            print("  ", str(error).split(";")[0])

        print("3. a commit in a loop")
        with Session(engine) as session:
            session.add_all(Book(title=f"Book {n}", author="A") for n in range(48))
            session.commit()
            books = list(session.scalars(select(Book)))
            commands = listen(engine)
            add_copy_to_all_badly(session, books)
            print("   books:", len(books), "commands:", len(commands))
        engine.dispose()
