"""Eight librarians lend 200 copies, with each of the three ways.

Run: uv run python -m lessons.lesson_39_last_copy.measure
"""

import time
from concurrent.futures import ThreadPoolExecutor

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import Base, Book, Lend, Loan
from lessons.lesson_39_last_copy.step3_better import WAYS

LIBRARIANS = 8
LOANS = 200


def lend_often(engine: Engine, lend: Lend, book_id: int, times: int) -> None:
    for member_id in range(times):
        with Session(engine) as session:
            lend(session, book_id, member_id)


def measure(lend: Lend, same_book: bool) -> float:
    with practice_database(pool_size=LIBRARIANS) as engine:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            books = [Book(title=f"Book {n}", copies=LOANS) for n in range(LIBRARIANS)]
            session.add_all(books)
            session.commit()
        start = time.perf_counter()
        with ThreadPoolExecutor(LIBRARIANS) as pool:
            for n in range(1, LIBRARIANS + 1):
                book_id = 1 if same_book else n
                pool.submit(lend_often, engine, lend, book_id, LOANS // LIBRARIANS)
        needed = time.perf_counter() - start
        with Session(engine) as session:
            assert session.scalar(select(func.count(Loan.id))) == LOANS
        return needed


if __name__ == "__main__":
    for name, lend in WAYS.items():
        own, same = measure(lend, same_book=False), measure(lend, same_book=True)
        print(f"{name:13} own book: {own:5.2f} s   same book: {same:5.2f} s")
