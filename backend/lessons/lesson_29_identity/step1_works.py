"""Step 1: one row is one object, five states, and the list of changes."""

import tempfile

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library, state

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)

        print("1. the same row is the same object")
        with Session(engine) as session:
            first = session.get(Book, 1)
            second = session.get(Book, 1)
            print("   the same object:", first is second)
            print("   questions sent:", len(commands))

        print("2. the life of an object")
        with Session(engine) as session:
            kim = Book(title="Kim", author="Rudyard Kipling")
            print("   just made:    ", state(kim))
            session.add(kim)
            print("   after add:    ", state(kim))
            session.commit()
            print("   after commit: ", state(kim))
        print("   after closing:", state(kim))

        print("3. many changes, few commands")
        commands.clear()
        with Session(engine) as session:
            dune = session.get(Book, 1)
            emma = session.get(Book, 2)
            dune.copies = 5
            dune.copies = 6
            dune.author = "F. Herbert"
            emma.copies = 2  # it is 2 already
            print("   touched objects:", len(session.dirty))
            session.commit()
        for command in commands:
            print("  ", command[:60])
        engine.dispose()
