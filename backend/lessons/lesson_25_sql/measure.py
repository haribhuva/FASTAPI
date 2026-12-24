"""One change and one search among 100,000 books: a JSON file and a table.

Run: uv run python -m lessons.lesson_25_sql.measure
"""

import itertools
import json
import tempfile
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from statistics import median

from lessons.lesson_25_sql.step3_better import change_copies, open_library

NUMBER_OF_BOOKS = 100_000


def milliseconds(work: Callable[[], object], times: int) -> float:
    results = []
    for _ in range(times):
        start = time.perf_counter()
        work()
        results.append((time.perf_counter() - start) * 1_000)
    return median(results)


if __name__ == "__main__":
    books = [
        {"id": n, "isbn": f"{n:013}", "title": f"Book {n}", "author": "A", "copies": 1}
        for n in range(1, NUMBER_OF_BOOKS + 1)
    ]
    Path("practice").mkdir(exist_ok=True)
    # Not in /tmp: on this computer /tmp is in memory, and we want a real disk.
    with tempfile.TemporaryDirectory(dir="practice") as folder:
        file = Path(folder) / "books.json"
        file.write_text(json.dumps(books))

        def change_json() -> None:
            all_books = json.loads(file.read_text())
            all_books[77_776]["copies"] = 5
            file.write_text(json.dumps(all_books))

        with closing(open_library(Path(folder) / "books.db")) as db:
            # `:id` is a `?` with a name. `executemany` runs once for each book.
            with db:
                db.executemany(
                    "INSERT INTO books VALUES (:id, :isbn, :title, :author, :copies)",
                    books,
                )

            def find(column: str, value: object) -> Callable[[], object]:
                question = f"SELECT * FROM books WHERE {column} = ?"
                assert len(db.execute(question, (value,)).fetchall()) == 1
                return lambda: db.execute(question, (value,)).fetchall()

            print(f"JSON: change one book   {milliseconds(change_json, 9):10.3f} ms")
            # Each time another number: SQLite does not write what is already there.
            numbers = itertools.count(1)
            change = milliseconds(lambda: change_copies(db, 77_777, next(numbers)), 51)
            print(f"table: change one book  {change:10.3f} ms")
            for column, value in [("id", 77_777), ("title", "Book 77777")]:
                needed = milliseconds(find(column, value), 51)
                print(f"table: find by {column:<8} {needed:10.3f} ms")
                plan = f"EXPLAIN QUERY PLAN SELECT * FROM books WHERE {column} = ?"
                print("   ", db.execute(plan, (value,)).fetchone()["detail"])
