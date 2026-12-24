"""Step 2: DO NOT USE IN PRODUCTION. An old copy, and a change that nobody sees."""

import tempfile

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library, state

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)

        print("1. an old copy on the desk")
        with Session(engine) as asha:
            emma = asha.get(Book, 2)
            print("   Asha sees copies:", emma.copies)
            with Session(engine) as ravi:
                ravi.get(Book, 2).copies = 0
                ravi.commit()
            commands = listen(engine)
            question = select(Book).where(Book.id == 2)
            emma = asha.scalars(question).one()
            print("   questions sent again:", len(commands))
            print("   Asha still sees:", emma.copies)
            print("   in the table:", asha.scalars(select(Book.copies)).all()[1])

        print("2. a change after the session is closed")
        with Session(engine) as session:
            dune = session.get(Book, 1)
        dune.copies = 99
        print("   state:", state(dune))
        with Session(engine) as session:
            session.commit()
            print("   saved copies:", session.get(Book, 1).copies)
        engine.dispose()
