"""Step 1: change many rows with one command."""

import tempfile

from sqlalchemy import delete, update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen
from lessons.lesson_34_bulk.library import open_library

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder, 1_000)
        commands = listen(engine)
        with Session(engine) as session:
            by_austen = Book.author == "Jane Austen"
            more = update(Book).where(by_austen).values(copies=Book.copies + 1)
            print("changed:", session.execute(more).rowcount)

            empty = delete(Book).where(Book.id > 900)
            print("deleted:", session.execute(empty).rowcount)
            session.commit()
        for command in commands:
            print("  ", command)
        engine.dispose()
