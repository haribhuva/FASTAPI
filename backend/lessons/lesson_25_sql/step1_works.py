"""Step 1: one table, and the four things that you can do with it."""

import sqlite3
from contextlib import closing
from pathlib import Path

FILE = Path("practice/library.db")

MAKE_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    title TEXT,
    author TEXT,
    copies INTEGER
)
"""


def add_book(db: sqlite3.Connection, title: str, author: str, copies: int) -> int:
    cursor = db.execute(
        "INSERT INTO books (title, author, copies) VALUES (?, ?, ?)",
        (title, author, copies),
    )
    db.commit()
    return cursor.lastrowid


def find_book(db: sqlite3.Connection, book_id: int) -> tuple | None:
    question = "SELECT id, title, author, copies FROM books WHERE id = ?"
    return db.execute(question, (book_id,)).fetchone()


if __name__ == "__main__":
    FILE.parent.mkdir(exist_ok=True)
    with closing(sqlite3.connect(FILE)) as db:
        db.execute(MAKE_TABLE)
        new_id = add_book(db, "Emma", "Jane Austen", 2)
        print("added:", find_book(db, new_id))

        db.execute("UPDATE books SET copies = ? WHERE id = ?", (5, new_id))
        db.commit()
        print("changed:", find_book(db, new_id))

        print("all books:")
        for row in db.execute("SELECT id, title, copies FROM books ORDER BY id"):
            print(" ", row)
