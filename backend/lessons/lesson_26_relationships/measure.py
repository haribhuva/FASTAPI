"""100,000 loans: one wide table against three tables that point at each other.

Run: uv run python -m lessons.lesson_26_relationships.measure
"""

import sqlite3
import tempfile
import time
from collections.abc import Callable
from contextlib import closing
from pathlib import Path
from statistics import median

from lessons.lesson_26_relationships.step1_works import MAKE_TABLES, WHO_HAS_WHAT
from lessons.lesson_26_relationships.step2_breaks import MAKE_WIDE_TABLE

LOANS, MEMBERS, BOOKS = 100_000, 1_000, 5_000


def milliseconds(work: Callable[[], object]) -> float:
    results = []
    for _ in range(9):
        start = time.perf_counter()
        work()
        results.append((time.perf_counter() - start) * 1_000)
    return median(results)


def title(n: int) -> str:
    return f"The long and surprising story of book number {n}"


def email(n: int) -> str:
    return f"member.number.{n}@example.com"


def fill(wide: sqlite3.Connection, split: sqlite3.Connection) -> None:
    pairs = [(n, n % BOOKS + 1, n % MEMBERS + 1) for n in range(1, LOANS + 1)]
    with wide:
        wide.execute(MAKE_WIDE_TABLE)
        wide.executemany(
            "INSERT INTO loans VALUES (?, ?, ?, ?, '2026-03-10')",
            [(n, title(b), f"Member {m}", email(m)) for n, b, m in pairs],
        )
    split.executescript(MAKE_TABLES)
    with split:
        split.executemany(
            "INSERT INTO books VALUES (?, ?)",
            [(b, title(b)) for b in range(1, BOOKS + 1)],
        )
        split.executemany(
            "INSERT INTO members VALUES (?, ?, ?)",
            [(m, f"Member {m}", email(m)) for m in range(1, MEMBERS + 1)],
        )
        split.executemany("INSERT INTO loans VALUES (?, ?, ?, '2026-03-10')", pairs)


if __name__ == "__main__":
    Path("practice").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="practice") as name:
        folder = Path(name)
        with (
            closing(sqlite3.connect(folder / "wide.db")) as wide,
            closing(sqlite3.connect(folder / "split.db")) as split,
        ):
            fill(wide, split)
            for file in ("wide", "split"):
                size = (folder / f"{file}.db").stat().st_size / 1_000_000
                print(f"{file:<6} size {size:.1f} MB")

            changed = 0

            def change(db: sqlite3.Connection, table: str, column: str) -> None:
                global changed
                changed += 1
                command = f"UPDATE {table} SET email = ? WHERE {column} = ?"
                key = "Member 7" if table == "loans" else 7
                with db:
                    db.execute(command, (f"new{changed}@example.com", key))
                rows = db.execute("SELECT changes()").fetchone()[0]
                assert rows == (100 if table == "loans" else 1)

            wide_change = milliseconds(lambda: change(wide, "loans", "member"))
            split_change = milliseconds(lambda: change(split, "members", "id"))
            print(f"wide   change an address {wide_change:8.1f} ms, 100 rows")
            print(f"split  change an address {split_change:8.1f} ms, 1 row")

            read_wide = "SELECT member, title, due FROM loans ORDER BY id"
            for limit in ("LIMIT 50", ""):
                for file, db, sql in (
                    ("wide", wide, read_wide),
                    ("split", split, WHO_HAS_WHAT),
                ):
                    full = f"{sql} {limit}"
                    needed = milliseconds(lambda d=db, q=full: d.execute(q).fetchall())
                    print(f"{file:<6} read {limit or 'all loans':<10} {needed:9.3f} ms")
