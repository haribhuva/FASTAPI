"""Step 1: the same tables, used through Core and through the ORM."""

import tempfile
from pathlib import Path

from sqlalchemy import insert, select
from sqlalchemy.orm import Session
from sqlalchemy.schema import CreateTable

from lessons.lesson_28_core_orm.models import Base, Book, make_engine

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        print(str(CreateTable(Book.__table__)).strip())
        Base.metadata.create_all(engine)

        print("--- Core: rows")
        with engine.begin() as connection:
            new = {"title": "Dune", "author": "Frank Herbert"}
            connection.execute(insert(Book).values(new))
            question = select(Book.id, Book.title).where(Book.copies > 0)
            print(question)
            print(connection.execute(question).all())

        print("--- ORM: objects")
        with Session(engine) as session:
            session.add(Book(title="Emma", author="Jane Austen", copies=2))
            session.commit()

        with Session(engine) as session:
            question = select(Book).where(Book.author == "Jane Austen")
            book = session.scalars(question).one()
            print(book.title, book.copies)
            book.copies = 3  # we only change the object
            session.commit()

        with Session(engine) as session:
            emma = session.get(Book, 2)
            print("after the change:", emma.title, emma.copies)
        engine.dispose()
