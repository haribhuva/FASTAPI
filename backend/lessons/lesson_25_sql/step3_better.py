"""Step 3: a table that protects its own facts, and safe questions."""

import sqlite3
from contextlib import closing
from pathlib import Path

FILE = Path("practice/safe_library.db")

MAKE_TABLE = """
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY,
    isbn TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL CHECK (title <> ''),
    author TEXT NOT NULL,
    copies INTEGER NOT NULL DEFAULT 1 CHECK (copies >= 0)
) STRICT
"""


def open_library(file: Path | str) -> sqlite3.Connection:
    db = sqlite3.connect(file)
    db.row_factory = sqlite3.Row
    db.execute(MAKE_TABLE)
    return db


def add_book(
    db: sqlite3.Connection, isbn: str, title: str, author: str, copies: int = 1
) -> int:
    with db:
        cursor = db.execute(
            "INSERT INTO books (isbn, title, author, copies) VALUES (?, ?, ?, ?)",
            (isbn, title, author, copies),
        )
    return cursor.lastrowid


def find_by_title(db: sqlite3.Connection, title: str) -> list[sqlite3.Row]:
    question = "SELECT id, title, author, copies FROM books WHERE title = ? ORDER BY id"
    return db.execute(question, (title,)).fetchall()


def change_copies(db: sqlite3.Connection, book_id: int, copies: int) -> bool:
    """Return False if there is no such book."""
    with db:
        cursor = db.execute(
            "UPDATE books SET copies = ? WHERE id = ?", (copies, book_id)
        )
    return cursor.rowcount == 1


if __name__ == "__main__":
    FILE.parent.mkdir(exist_ok=True)
    FILE.unlink(missing_ok=True)  # start again with an empty table
    with closing(open_library(FILE)) as db:
        add_book(db, "111", "Emma", "Jane Austen", 2)
        add_book(db, "222", "The Handmaid's Tale", "Margaret Atwood")
        bad_books = [
            ("111", "Emma", "Jane Austen", 2),
            ("333", None, "Nobody", 1),
            ("444", "Dune", "Frank Herbert", -5),
            ("555", "Dune", "Frank Herbert", "many"),
        ]
        for book in bad_books:
            try:
                add_book(db, *book)
            except sqlite3.IntegrityError as error:
                print("refused:", error)

        for title in ["The Handmaid's Tale", "x' OR 'a' = 'a"]:
            print(f"{title!r}: {[dict(row) for row in find_by_title(db, title)]}")
        print("book 1 changed:", change_copies(db, 1, 5))
        print("book 99 changed:", change_copies(db, 99, 5))
