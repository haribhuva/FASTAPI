"""How much time does the cache save?

Run: uv run python -m lessons.lesson_72_redis.measure
"""

import time
from collections.abc import Callable

from app.practice_database import practice_database
from app.practice_redis import practice_cache
from lessons.lesson_71_profiling.library import load_test
from lessons.lesson_72_redis.library import ask_database, fill
from lessons.lesson_72_redis.step3_better import best_books


def middle(work: Callable[[], object], times: int = 50) -> float:
    needed = []
    for _ in range(times):
        start = time.perf_counter()
        work()
        needed.append((time.perf_counter() - start) * 1000)
    return sorted(needed)[times // 2]


def one_book(engine) -> None:  # noqa: ANN001
    """A question that is quick already: one row, found by its number."""
    with engine.connect() as connection:
        connection.exec_driver_sql("SELECT * FROM books WHERE id = 7").all()


if __name__ == "__main__":
    with practice_database(pool_size=10) as engine, practice_cache() as cache:
        fill(engine)
        with engine.begin() as connection:
            connection.exec_driver_sql(
                "CREATE TABLE books AS SELECT n AS id, 'Book ' || n AS title"
                " FROM generate_series(1, 10000) AS n"
            )
            connection.exec_driver_sql("ALTER TABLE books ADD PRIMARY KEY (id)")
        best_books(cache, engine)
        ways = {
            "best books, database": lambda: ask_database(engine),
            "best books, cache": lambda: best_books(cache, engine),
        }
        for name, work in ways.items():
            print(f"{name:22} {middle(work):6.2f} ms   {load_test(work, visitors=8)}")
        print(f"{'one book, database':22} {middle(lambda: one_book(engine)):6.2f} ms")
