"""How many connections are best for many short questions?

Run: uv run python -m lessons.lesson_46_pool.measure
"""

import time
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import text

from app.practice_database import practice_database

QUESTIONS = 600
VISITORS = 40
# A small calculation, so that the server's processor has something to do.
WORK = text("SELECT sum(n * n) FROM generate_series(1, 20000) AS n")


def questions_each_second(size: int) -> float:
    with practice_database(pool_size=size, max_overflow=0, pool_timeout=60) as engine:
        warm = [engine.connect() for _ in range(size)]
        for connection in warm:
            connection.close()

        def ask(_: int) -> None:
            with engine.connect() as connection:
                connection.execute(WORK)

        start = time.perf_counter()
        with ThreadPoolExecutor(VISITORS) as pool:
            list(pool.map(ask, range(QUESTIONS)))
        return QUESTIONS / (time.perf_counter() - start)


if __name__ == "__main__":
    for size in (1, 2, 5, 10, 20, 40):
        speed = questions_each_second(size)
        print(f"{size:3} connections: {speed:5.0f} questions each second")
