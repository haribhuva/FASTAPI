"""A library with many books. The tables are those of lesson 28."""

from pathlib import Path

from sqlalchemy import Engine, insert
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, make_engine


def open_library(folder: str | Path, number_of_books: int) -> Engine:
    """Every second book is by Jane Austen. Each has one copy."""
    engine = make_engine(Path(folder) / "library.db")
    Base.metadata.create_all(engine)
    authors = ("Jane Austen", "Frank Herbert")
    books = [
        {"title": f"Book {n}", "author": authors[(n - 1) % 2], "copies": 1}
        for n in range(1, number_of_books + 1)
    ]
    with Session(engine) as session:
        session.execute(insert(Book), books)
        session.commit()
    return engine
