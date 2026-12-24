"""Step 1: when does SQL leave the desk? Flush, autoflush, commit and expiry."""

import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library


def show(title: str, commands: list[str]) -> None:
    words = [command.split()[0] for command in commands]
    print(f"{title:<28}{' '.join(words) or '-'}")
    commands.clear()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)
        with Session(engine) as session, Session(engine) as visitor:
            kim = Book(title="Kim", author="Rudyard Kipling")
            session.add(kim)
            show("after add", commands)
            print("  number of the book:", kim.id)

            session.flush()
            show("after flush", commands)
            print("  number of the book:", kim.id)
            seen = visitor.scalars(select(Book.title)).all()
            print("  another visitor sees:", seen)
            commands.clear()

            kim.copies = 4
            show("after a change", commands)
            copies = session.scalars(select(Book.copies).where(Book.id == kim.id)).one()
            show("after a question", commands)
            print("  the answer:", copies)

            session.commit()
            show("after commit", commands)
            print("  title:", kim.title)
            show("after reading the title", commands)
        engine.dispose()
