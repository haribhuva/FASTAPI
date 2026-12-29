"""Eight librarians add copies, with three isolation levels.

Run: uv run python -m lessons.lesson_38_isolation.measure
"""

import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_38_isolation.library import Base, Book, open_session
from lessons.lesson_38_isolation.step3_better import run_safely

LIBRARIANS = 8
JOBS = 50


def work(engine: Engine, level: str, book_ids: list[int], tries: Counter) -> None:
    for number in range(JOBS):

        def add_copy(session: Session, number: int = number) -> None:
            tries["tries"] += 1
            session.get_one(Book, book_ids[number % len(book_ids)]).copies += 1

        run_safely(lambda: open_session(engine, level), add_copy, attempts=1_000)


def measure(engine: Engine, level: str, same_book: bool) -> None:
    with Session(engine) as session:
        for book in session.scalars(select(Book)):
            book.copies = 0
        session.commit()
    tries = Counter()
    start = time.perf_counter()
    with ThreadPoolExecutor(LIBRARIANS) as pool:
        for n in range(1, LIBRARIANS + 1):
            pool.submit(work, engine, level, [1 if same_book else n], tries)
    needed = time.perf_counter() - start
    with Session(engine) as session:
        copies = sum(book.copies for book in session.scalars(select(Book)))
    kind = "same book" if same_book else "own book "
    print(
        f"{level:16} {kind} {needed:6.2f} s", tries["tries"], "tries,", copies, "copies"
    )


if __name__ == "__main__":
    with practice_database(pool_size=LIBRARIANS) as engine:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add_all([Book(title=f"Book {n}", copies=0) for n in range(8)])
            session.commit()
        for level in ("READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"):
            for same_book in (False, True):
                measure(engine, level, same_book)
