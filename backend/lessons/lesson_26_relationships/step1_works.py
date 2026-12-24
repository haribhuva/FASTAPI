"""Step 1: three tables that point at each other, and a join that connects them."""

import sqlite3
from contextlib import closing

MAKE_TABLES = """
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
) STRICT;

CREATE TABLE members (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    book_id INTEGER NOT NULL REFERENCES books (id),
    member_id INTEGER NOT NULL REFERENCES members (id),
    due TEXT NOT NULL
) STRICT;
"""

WHO_HAS_WHAT = """
SELECT members.name, books.title, loans.due
FROM loans
JOIN members ON members.id = loans.member_id
JOIN books ON books.id = loans.book_id
ORDER BY loans.id
"""


def open_library() -> sqlite3.Connection:
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    # SQLite checks references only if each connection asks for it.
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(MAKE_TABLES)
    return db


def add_examples(db: sqlite3.Connection) -> None:
    with db:
        db.execute("INSERT INTO books VALUES (1, 'Dune'), (2, 'Emma'), (3, 'Kim')")
        db.execute(
            "INSERT INTO members VALUES"
            " (1, 'Asha', 'asha@example.com'), (2, 'Ravi', 'ravi@example.com')"
        )
        db.execute(
            "INSERT INTO loans VALUES (1, 1, 1, '2026-03-10'),"
            " (2, 2, 1, '2026-03-12'), (3, 2, 2, '2026-03-15')"
        )


if __name__ == "__main__":
    with closing(open_library()) as db:
        add_examples(db)
        for row in db.execute(WHO_HAS_WHAT):
            print(dict(row))
