"""Step 4: a second database for reading. A model: we copy the new rows by hand."""

import time
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, create_engine, text

from app.practice_database import practice_database

ADD = text("INSERT INTO books (title) VALUES (:title)")
COUNT = text("SELECT count(*) FROM books")
READ_ONLY = "-c search_path=copy -c default_transaction_read_only=on"


class Library:
    """Write to the main database. Read from the copy, if that is good enough."""

    def __init__(self, main: Engine, copy: Engine, delay: float = 1.0) -> None:
        self.main = main
        self.copy = copy
        self.delay = delay
        self.wrote_at: dict[int, float] = {}

    def add_book(self, member_id: int, title: str) -> None:
        with self.main.begin() as connection:
            connection.execute(ADD, {"title": title})
        self.wrote_at[member_id] = time.monotonic()

    def engine_for(self, member_id: int) -> Engine:
        """Members who have just changed something must see it."""
        wrote_at = self.wrote_at.get(member_id)
        if wrote_at is not None and time.monotonic() - wrote_at < self.delay:
            return self.main
        return self.copy

    def count_books(self, member_id: int) -> int:
        with self.engine_for(member_id).connect() as connection:
            return connection.scalar(COUNT)


def catch_up(main: Engine) -> None:
    """Do what a real replica does by itself, a moment later."""
    with main.begin() as connection:
        connection.execute(
            text(
                "INSERT INTO copy.books SELECT * FROM public.books"
                " WHERE id NOT IN (SELECT id FROM copy.books)"
            )
        )


@contextmanager
def two_databases() -> Iterator[tuple[Engine, Engine]]:
    with practice_database() as main:
        with main.begin() as connection:
            connection.execute(
                text("CREATE TABLE books (id serial PRIMARY KEY, title varchar)")
            )
            connection.execute(text("CREATE SCHEMA copy"))
            connection.execute(
                text("CREATE TABLE copy.books (id integer PRIMARY KEY, title varchar)")
            )
        copy = create_engine(main.url, connect_args={"options": READ_ONLY})
        try:
            yield main, copy
        finally:
            copy.dispose()


if __name__ == "__main__":
    with two_databases() as (main, copy):
        always_copy = Library(main, copy, delay=0)
        always_copy.add_book(member_id=1, title="Dune")
        print("Ana adds a book. She sees", always_copy.count_books(1), "books")
        careful = Library(main, copy)
        careful.add_book(member_id=1, title="Dune")
        print("With the rule: Ana sees", careful.count_books(1), "books")
        print("Ben sees", careful.count_books(2), "books")
        catch_up(main)
        print("A moment later: Ben sees", careful.count_books(2), "books")
