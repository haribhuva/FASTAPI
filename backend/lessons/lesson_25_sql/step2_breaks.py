"""Step 2: DO NOT USE IN PRODUCTION. Three ways to lose or spoil your books."""

import json
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import closing
from pathlib import Path

from lessons.lesson_25_sql.step1_works import MAKE_TABLE, add_book

NUMBER_OF_BOOKS = 100_000


def save_as_json(file: Path) -> None:
    """Write all books again, as we must after each change of a JSON file."""
    books = [{"id": n, "title": f"Book {n}"} for n in range(1, NUMBER_OF_BOOKS + 1)]
    with file.open("w") as target:
        json.dump(books, target)


def crash_while_saving(file: Path) -> None:
    """Let another program save the books, and kill it halfway."""
    program = (
        "from pathlib import Path\n"
        "from lessons.lesson_25_sql.step2_breaks import save_as_json\n"
        f"while True: save_as_json(Path({str(file)!r}))"
    )
    full_size = file.stat().st_size
    writer = subprocess.Popen([sys.executable, "-c", program])
    try:
        while not 0 < file.stat().st_size < full_size:
            if writer.poll() is not None:
                raise RuntimeError("the writer stopped by itself")
            time.sleep(0.0001)
    finally:
        writer.kill()
        writer.wait()


def can_be_read(file: Path) -> bool:
    try:
        json.loads(file.read_text())
    except json.JSONDecodeError:
        return False
    return True


def find_by_title_badly(db: sqlite3.Connection, title: str) -> list[tuple]:
    # The mistake: the visitor's words become part of the command.
    return db.execute(f"SELECT id, title FROM books WHERE title = '{title}'").fetchall()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "books.json"
        save_as_json(file)
        print("1. a crash while saving a JSON file")
        print("   readable before:", can_be_read(file))
        crash_while_saving(file)
        print("   readable after: ", can_be_read(file))

    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(MAKE_TABLE)
        print("2. a table without rules")
        add_book(db, "Emma", "Jane Austen", 2)
        add_book(db, "Emma", "Jane Austen", 2)
        add_book(db, None, "Nobody", -5)
        add_book(db, "Dune", "Frank Herbert", "many")
        for row in db.execute("SELECT * FROM books"):
            print("  ", row)

        print("3. a visitor's words inside the command")
        try:
            find_by_title_badly(db, "The Handmaid's Tale")
        except sqlite3.OperationalError as error:
            print("   a normal title:", error)
        found = find_by_title_badly(db, "x' OR 'a' = 'a")
        print("   a strange title finds", len(found), "books")
