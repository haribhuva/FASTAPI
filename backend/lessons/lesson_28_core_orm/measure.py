"""Objects, rows or a finished answer: the same question about 100,000 books.

Run: uv run python -m lessons.lesson_28_core_orm.measure
"""

import tempfile
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, make_engine
from lessons.lesson_28_core_orm.step2_breaks import add_many_books
from lessons.lesson_28_core_orm.step3_better import count_copies


def with_objects(session: Session) -> int:
    return sum(book.copies for book in session.scalars(select(Book)).all())


def with_rows(session: Session) -> int:
    question = select(Book.id, Book.title, Book.author, Book.copies)
    return sum(row.copies for row in session.execute(question).all())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db")
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            add_many_books(session)

        def once(work: Callable[[Session], int]) -> None:
            with Session(engine) as session:
                assert work(session) == 200_000

        for name, work in (
            ("objects", with_objects),
            ("rows", with_rows),
            ("sum in the database", count_copies),
        ):
            times = []
            for _ in range(9):
                start = time.perf_counter()
                once(work)
                times.append((time.perf_counter() - start) * 1_000)
            # Memory is measured in a run of its own, because it slows Python down.
            tracemalloc.start()
            once(work)
            memory = tracemalloc.get_traced_memory()[1] / 1_000_000
            tracemalloc.stop()
            print(f"{name:<20} {median(times):8.1f} ms {memory:8.2f} MB")
        engine.dispose()
