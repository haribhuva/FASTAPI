"""Step 3: all or nothing, and every connection goes back to the pool."""

import tempfile
from pathlib import Path

from sqlalchemy import Engine, text

from lessons.lesson_27_engine.library import (
    copies,
    fill,
    make_engine,
    number_of_loans,
)

TAKE_COPY = text("UPDATE books SET copies = copies - 1 WHERE id = :id AND copies > 0")
WRITE_LOAN = text("INSERT INTO loans (book_id, member) VALUES (:id, :member)")


class NoCopyLeftError(Exception):
    pass


def lend(engine: Engine, book_id: int, member: str) -> None:
    with engine.begin() as connection:
        taken = connection.execute(TAKE_COPY, {"id": book_id})
        if taken.rowcount == 0:
            raise NoCopyLeftError
        if member == "Ravi":
            raise RuntimeError("the program stops here")
        connection.execute(WRITE_LOAN, {"id": book_id, "member": member})


def title(engine: Engine, book_id: int) -> str:
    with engine.connect() as connection:
        question = text("SELECT title FROM books WHERE id = :id")
        return connection.execute(question, {"id": book_id}).scalar_one()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        engine = make_engine(Path(folder) / "library.db", pool_timeout=2)
        fill(engine)
        for member in ("Ravi", "Asha", "Mina"):
            try:
                lend(engine, 1, member)
                print(member, "has the book")
            except (RuntimeError, NoCopyLeftError) as error:
                print(member, "has no book:", repr(error))
            with engine.connect() as connection:
                left, loans = copies(connection, 1), number_of_loans(connection)
                print(f"   copies: {left}, loans: {loans}")

        for _ in range(1_000):
            title(engine, 1)
        print("1,000 questions, open connections:", engine.pool.checkedin())
        engine.dispose()
