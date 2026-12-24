"""Step 3: every fact in one place, and questions across all tables."""

import sqlite3
from contextlib import closing

from lessons.lesson_26_relationships.step1_works import add_examples, open_library

MAKE_REVIEWS = """
CREATE TABLE reviews (
    book_id INTEGER NOT NULL REFERENCES books (id) ON DELETE CASCADE,
    member_id INTEGER NOT NULL REFERENCES members (id),
    stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    PRIMARY KEY (book_id, member_id)
) STRICT
"""

LOANS_OF_EACH_BOOK = """
SELECT books.title, count(loans.id) AS loans
FROM books
LEFT JOIN loans ON loans.book_id = books.id
GROUP BY books.id
ORDER BY books.id
"""


def open_full_library() -> sqlite3.Connection:
    db = open_library()
    db.execute(MAKE_REVIEWS)
    add_examples(db)
    return db


def try_to(db: sqlite3.Connection, what: str, command: str) -> None:
    try:
        with db:
            db.execute(command)
        print(f"{what}: done")
    except sqlite3.IntegrityError as error:
        print(f"{what}: refused, {error}")


if __name__ == "__main__":
    with closing(open_full_library()) as db:
        try_to(db, "lend a missing book", "INSERT INTO loans VALUES (4, 999, 1, 'x')")
        try_to(db, "delete a lent book", "DELETE FROM books WHERE id = 1")
        try_to(db, "review Kim", "INSERT INTO reviews VALUES (3, 1, 5)")
        try_to(db, "review Kim again", "INSERT INTO reviews VALUES (3, 1, 1)")

        with db:
            db.execute("UPDATE members SET email = 'asha@new.example' WHERE id = 1")
        for row in db.execute(LOANS_OF_EACH_BOOK):
            print(dict(row))

        try_to(db, "delete Kim", "DELETE FROM books WHERE id = 3")
        print("reviews left:", db.execute("SELECT count(*) FROM reviews").fetchone()[0])
