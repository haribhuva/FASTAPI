"""The small database of this lesson: books, and who has them."""

from pathlib import Path

from sqlalchemy import Connection, Engine, create_engine, event, text

MAKE_BOOKS = """
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    copies INTEGER NOT NULL CHECK (copies >= 0)
) STRICT
"""
MAKE_LOANS = """
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books (id),
    member TEXT NOT NULL
) STRICT
"""
EXAMPLES = "INSERT INTO books VALUES (1, 'Dune', 1), (2, 'Emma', 2)"


def make_engine(file: Path, **options: object) -> Engine:
    engine = create_engine(f"sqlite:///{file}", **options)

    @event.listens_for(engine, "connect")
    def check_references(connection, record) -> None:  # noqa: ANN001
        # SQLite needs this once for each new connection (lesson 26).
        connection.execute("PRAGMA foreign_keys = ON")

    return engine


def fill(engine: Engine) -> None:
    with engine.begin() as connection:
        for command in (MAKE_BOOKS, MAKE_LOANS, EXAMPLES):
            connection.execute(text(command))


def copies(connection: Connection, book_id: int) -> int:
    question = text("SELECT copies FROM books WHERE id = :id")
    return connection.execute(question, {"id": book_id}).scalar_one()


def number_of_loans(connection: Connection) -> int:
    return connection.execute(text("SELECT count(*) FROM loans")).scalar_one()
