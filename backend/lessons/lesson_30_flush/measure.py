"""200 changed books: a commit for each one, or one commit for all.

Run: uv run python -m lessons.lesson_30_flush.measure
"""

import tempfile
import time
from pathlib import Path
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library
from lessons.lesson_30_flush.step2_breaks import add_copy_to_all_badly
from lessons.lesson_30_flush.step3_better import add_copy_to_all

if __name__ == "__main__":
    Path("practice").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="practice") as folder:
        engine = open_library(folder)
        with Session(engine) as session:
            session.add_all(Book(title=f"Book {n}", author="A") for n in range(198))
            session.commit()
        commands = listen(engine)
        for name, work in (
            ("200 commits", add_copy_to_all_badly),
            ("one commit", add_copy_to_all),
        ):
            results = []
            for _ in range(5):
                with Session(engine) as session:
                    books = list(session.scalars(select(Book)))
                    commands.clear()
                    start = time.perf_counter()
                    work(session, books)
                    results.append((time.perf_counter() - start) * 1_000)
            print(f"{name:<14}{len(commands):5} commands {median(results):9.1f} ms")
        engine.dispose()
