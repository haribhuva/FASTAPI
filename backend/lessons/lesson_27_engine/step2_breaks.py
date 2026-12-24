"""Step 2: DO NOT USE IN PRODUCTION. Half a loan, and connections that never return."""

import tempfile
import time
from pathlib import Path

from sqlalchemy import Engine, text
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from lessons.lesson_27_engine.library import (
    copies,
    fill,
    make_engine,
    number_of_loans,
)

TAKE_COPY = text("UPDATE books SET copies = copies - 1 WHERE id = :id")
WRITE_LOAN = text("INSERT INTO loans (book_id, member) VALUES (:id, :member)")


def lend_badly(engine: Engine, book_id: int, member: str) -> None:
    with engine.connect() as connection:
        connection.execute(TAKE_COPY, {"id": book_id})
        connection.commit()  # The mistake: the work is only half done.
        if member == "Ravi":
            raise RuntimeError("the program stops here")
        connection.execute(WRITE_LOAN, {"id": book_id, "member": member})
        connection.commit()


def title_badly(engine: Engine, book_id: int, kept: list) -> str:
    connection = engine.connect()  # The mistake: nobody gives it back.
    kept.append(connection)  # as if some other part of the program still held it
    question = text("SELECT title FROM books WHERE id = :id")
    return connection.execute(question, {"id": book_id}).scalar_one()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db", pool_timeout=2)
        fill(engine)

        print("1. a crash between two commits")
        try:
            lend_badly(engine, 1, "Ravi")
        except RuntimeError as error:
            print("  ", error)
        with engine.connect() as connection:
            print("   copies of Dune:", copies(connection, 1))
            print("   loans:", number_of_loans(connection))

        print("2. connections that never come back")
        kept = []
        start = time.perf_counter()
        try:
            for _ in range(20):
                title_badly(engine, 1, kept)
        except PoolTimeoutError as error:
            print("   questions answered:", len(kept))
            waited = time.perf_counter() - start
            print(f"   question {len(kept) + 1} waited {waited:.1f} s")
            print("  ", str(error).split(" (")[0])
        for connection in kept:
            connection.close()
        engine.dispose()
