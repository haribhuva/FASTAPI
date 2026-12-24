"""What does a new connection cost, and what does a commit cost?

Run: uv run python -m lessons.lesson_27_engine.measure
"""

import tempfile
import time
from collections.abc import Callable
from pathlib import Path
from statistics import median

from sqlalchemy import NullPool, text

from lessons.lesson_27_engine.library import copies, fill, make_engine

WRITE = text("INSERT INTO loans (book_id, member) VALUES (1, 'Asha')")
NUMBER_OF_LOANS = 200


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
        file = Path(folder) / "library.db"
        pooled = make_engine(file)
        fill(pooled)
        without_pool = make_engine(file, poolclass=NullPool)

        for name, engine in (("new each time", without_pool), ("pool", pooled)):

            def ask(engine=engine) -> None:  # noqa: ANN001
                with engine.connect() as connection:
                    copies(connection, 1)

            print(f"one question, {name:<14} {milliseconds(ask, 1_001):9.3f} ms")

        def many_commits() -> None:
            for _ in range(NUMBER_OF_LOANS):
                with pooled.begin() as connection:
                    connection.execute(WRITE)

        def one_commit() -> None:
            with pooled.begin() as connection:
                for _ in range(NUMBER_OF_LOANS):
                    connection.execute(WRITE)

        print(f"200 loans, 200 commits     {milliseconds(many_commits, 3):9.3f} ms")
        print(f"200 loans, 1 commit        {milliseconds(one_commit, 9):9.3f} ms")
        pooled.dispose()
