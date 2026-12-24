"""How much work does the Session save?

Run: uv run python -m lessons.lesson_29_identity.measure
"""

import tempfile
import time
from collections.abc import Callable
from statistics import median

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library

TIMES = 1_000

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = open_library(folder)
        commands = listen(engine)

        def report(name: str, work: Callable[[Session], None]) -> None:
            results = []
            for _ in range(9):
                commands.clear()
                with Session(engine) as session:
                    start = time.perf_counter()
                    work(session)
                    results.append((time.perf_counter() - start) * 1_000)
            print(f"{name:<24}{len(commands):6} questions{median(results):9.1f} ms")

        def with_get(session: Session) -> None:
            for _ in range(TIMES):
                book = session.get(Book, 1)  # noqa: F841  keep it on the desk

        def with_select(session: Session) -> None:
            for _ in range(TIMES):
                book = session.scalars(select(Book).where(Book.id == 1)).one()  # noqa: F841

        report("get, 1,000 times", with_get)
        report("select, 1,000 times", with_select)
        engine.dispose()
