"""Step 2: DO NOT USE IN PRODUCTION. One wide table, and references nobody checks."""

import sqlite3
from contextlib import closing

MAKE_WIDE_TABLE = """
CREATE TABLE loans (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    member TEXT NOT NULL,
    email TEXT NOT NULL,
    due TEXT NOT NULL
) STRICT
"""


def make_wide_table(db: sqlite3.Connection) -> None:
    db.execute(MAKE_WIDE_TABLE)
    with db:
        db.execute(
            "INSERT INTO loans VALUES"
            " (1, 'Dune', 'Asha', 'asha@example.com', '2026-03-10'),"
            " (2, 'Emma', 'Asha', 'asha@example.com', '2026-03-12'),"
            " (3, 'Emma', 'Ravi', 'ravi@example.com', '2026-03-15')"
        )


if __name__ == "__main__":
    with closing(sqlite3.connect(":memory:")) as db:
        make_wide_table(db)
        question = "SELECT DISTINCT email FROM loans WHERE member = 'Asha'"

        print("1. Asha has a new address, and we change it in one loan")
        db.execute("UPDATE loans SET email = 'asha@new.example' WHERE id = 1")
        print("   her addresses:", [row[0] for row in db.execute(question)])

        print("2. Ravi brings his only book back, and we delete the loan")
        db.execute("DELETE FROM loans WHERE id = 3")
        ravi = db.execute("SELECT * FROM loans WHERE member = 'Ravi'").fetchall()
        print("   what we know about Ravi:", ravi)

    with closing(sqlite3.connect(":memory:")) as db:
        print("3. SQLite does not check references, unless we ask")
        db.execute("CREATE TABLE books (id INTEGER PRIMARY KEY) STRICT")
        db.execute("CREATE TABLE loans (book_id INTEGER REFERENCES books (id)) STRICT")
        db.execute("INSERT INTO loans VALUES (999)")
        print("   lent book:", db.execute("SELECT book_id FROM loans").fetchone()[0])
        print("   books:", db.execute("SELECT * FROM books").fetchall())
