"""A large table, and a visitor who wants something from it all the time."""

import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, text

from lessons.lesson_41_indexes.library import do

BOOKS = 400_000
READ = "SELECT title FROM books WHERE id = 7"
WRITE = "UPDATE books SET copies = copies + 1 WHERE id = 7"


def fill(engine: Engine, books: int = BOOKS) -> None:
    do(engine, "CREATE TABLE books (id serial PRIMARY KEY, title text, copies integer)")
    with engine.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO books (title, copies) SELECT 'Book ' || n, 1"
                " FROM generate_series(1, CAST(:books AS integer)) AS n"
            ),
            {"books": books},
        )


class Visitor(threading.Thread):
    """Send the same command again and again, and remember the longest wait."""

    def __init__(self, engine: Engine, command: str) -> None:
        # daemon: this thread must not keep the program alive at the end.
        super().__init__(daemon=True)
        self.engine, self.command = engine, command
        self.longest = 0.0
        # Event: a flag that one thread sets, and another one looks at.
        self.finished = threading.Event()

    def run(self) -> None:
        with self.engine.connect() as connection:
            while not self.finished.is_set():
                start = time.perf_counter()
                connection.execute(text(self.command))
                connection.commit()
                self.longest = max(self.longest, time.perf_counter() - start)
                time.sleep(0.002)


@contextmanager
def visitors(engine: Engine) -> Iterator[dict[str, Visitor]]:
    """A reader and a writer are busy while your code runs."""
    both = {"read": Visitor(engine, READ), "write": Visitor(engine, WRITE)}
    for visitor in both.values():
        visitor.start()
    time.sleep(0.2)
    try:
        yield both
    finally:
        time.sleep(0.2)
        for visitor in both.values():
            visitor.finished.set()
        for visitor in both.values():
            visitor.join()


def outside_a_transaction(engine: Engine, command: str) -> None:
    """Some commands, such as CREATE INDEX CONCURRENTLY, refuse a transaction."""
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text(command))
