"""Two librarians move copies in opposite directions, with and without an order.

Run: uv run python -m lessons.lesson_40_idempotency.measure
"""

import time
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_38_isolation.step3_better import run_safely
from lessons.lesson_40_idempotency.step1_works import copies, make_two_books, move
from lessons.lesson_40_idempotency.step3_better import move_in_order

MOVES = 25


def measure(engine: Engine, way: Callable[[Session, int, int], None]) -> str:
    tries = Counter()

    def often(source: int, target: int) -> None:
        def job(session: Session) -> None:
            tries["all"] += 1
            way(session, source, target)

        for _ in range(MOVES):
            run_safely(lambda: Session(engine), job, attempts=100)

    start = time.perf_counter()
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(often, [1, 2], [2, 1]))
    needed = time.perf_counter() - start
    return f"{needed:6.2f} s, deadlocks: {tries['all'] - 2 * MOVES}"


if __name__ == "__main__":
    for name, way in {"any order": move, "same order": move_in_order}.items():
        with practice_database() as engine, Session(engine) as session:
            make_two_books(session)
            print(f"{name:11}{measure(engine, way)}, copies: {copies(session)}")
