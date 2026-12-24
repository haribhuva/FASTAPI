"""What does a session for each request cost?

Run: uv run python -m lessons.lesson_31_db_fastapi.measure
"""

import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from statistics import median

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lessons.lesson_31_db_fastapi.models import Base, Book


def milliseconds(work: Callable[[], object], times: int) -> float:
    results = []
    for _ in range(times):
        start = time.perf_counter()
        work()
        results.append((time.perf_counter() - start) * 1_000)
    return median(results)


if __name__ == "__main__":
    Path("practice").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="practice") as folder:
        url = f"sqlite:///{folder}/library.db"
        engine = create_engine(url)
        Base.metadata.create_all(engine)
        new_session = sessionmaker(engine, expire_on_commit=False)
        with new_session() as session:
            session.add(Book(title="Dune"))
            session.commit()
        shelf = {1: "Dune"}
        numbers = iter(range(1_000_000))

        def only_open() -> None:
            with new_session():
                pass

        def read() -> None:
            with new_session() as session:
                assert session.get(Book, 1).title == "Dune"

        def read_with_a_new_engine() -> None:
            own = create_engine(url)
            with sessionmaker(own)() as session:
                assert session.get(Book, 1).title == "Dune"
            own.dispose()

        def write() -> None:
            with new_session() as session:
                session.add(Book(title=f"Book {next(numbers)}"))
                session.commit()

        print(
            f"a dictionary               {milliseconds(lambda: shelf[1], 999):8.4f} ms"
        )
        print(f"open and close a session   {milliseconds(only_open, 999):8.4f} ms")
        print(f"session, read one book     {milliseconds(read, 999):8.4f} ms")
        engine_time = milliseconds(read_with_a_new_engine, 199)
        print(f"the same, new engine       {engine_time:8.4f} ms")
        print(f"session, add one book      {milliseconds(write, 99):8.4f} ms")
        engine.dispose()
