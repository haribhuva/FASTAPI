"""Delete one book with 10,000 reviews: in Python, or in the database.

Run: uv run python -m lessons.lesson_32_cascades.measure
"""

import tempfile
import time
from pathlib import Path
from statistics import median

from sqlalchemy import ForeignKey, event, insert
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    Session,
    mapped_column,
    relationship,
)

from lessons.lesson_32_cascades.library import Base, Book, Review, make_engine

NUMBER_OF_REVIEWS = 10_000


class PythonBase(DeclarativeBase):
    pass


class PythonBook(PythonBase):
    """The same, but the Session itself finds and deletes the reviews."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    reviews: Mapped[list[PythonReview]] = relationship(cascade="all, delete-orphan")


class PythonReview(PythonBase):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    stars: Mapped[int]


if __name__ == "__main__":
    for name, base, book, review in (
        ("in Python", PythonBase, PythonBook, PythonReview),
        ("in the database", Base, Book, Review),
    ):
        with tempfile.TemporaryDirectory() as folder:
            engine = make_engine(Path(folder) / "library.db", base)
            sent = []

            @event.listens_for(engine, "before_cursor_execute")
            def write_down(connection, cursor, command, values, *rest) -> None:  # noqa: ANN001, ANN002
                sent.append(len(values) if isinstance(values, list) else 1)  # noqa: B023

            results = []
            for _ in range(5):
                with Session(engine) as session:
                    session.add(book(id=1, title="Emma"))
                    session.flush()
                    rows = [{"book_id": 1, "stars": 5}] * NUMBER_OF_REVIEWS
                    session.execute(insert(review), rows)
                    session.commit()
                sent.clear()
                with Session(engine) as session:
                    start = time.perf_counter()
                    session.delete(session.get_one(book, 1))
                    session.commit()
                    results.append((time.perf_counter() - start) * 1_000)
            print(f"{name:<18}{median(results):8.1f} ms, rows named: {sum(sent)}")
            engine.dispose()
