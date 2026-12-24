"""One more copy for 10,000 of 20,000 books: with objects, and with one command.

Run: uv run python -m lessons.lesson_34_bulk.measure
"""

import tempfile
import time
from collections.abc import Callable
from statistics import median

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_34_bulk.library import open_library

BY_AUSTEN = Book.author == "Jane Austen"


def with_objects(session: Session) -> None:
    for book in session.scalars(select(Book).where(BY_AUSTEN)):
        book.copies += 1
    session.commit()


def with_one_command(session: Session, mode: str | bool) -> None:
    more = update(Book).where(BY_AUSTEN).values(copies=Book.copies + 1)
    session.execute(more, execution_options={"synchronize_session": mode})
    session.commit()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder, 20_000)

        def report(name: str, work: Callable[[Session], None], loaded: bool) -> None:
            results = []
            for _ in range(7):
                with Session(engine) as session:
                    books = session.scalars(select(Book)).all() if loaded else []
                    start = time.perf_counter()
                    work(session)
                    results.append((time.perf_counter() - start) * 1_000)
                    del books
            print(f"{name:<28}{median(results):8.1f} ms")

        report("objects", with_objects, False)
        report("one command, empty desk", lambda s: with_one_command(s, "auto"), False)
        print("With 20,000 objects on the desk:")
        for mode in ("evaluate", "fetch", False):
            report(f"  {mode}", lambda s, m=mode: with_one_command(s, m), True)
        engine.dispose()
