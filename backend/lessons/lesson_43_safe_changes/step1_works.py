"""Step 1: a new column for 400,000 books, in a moment."""

import time

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do
from lessons.lesson_43_safe_changes.library import fill

QUICK = "ALTER TABLE books ADD COLUMN language text NOT NULL DEFAULT 'unknown'"

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        start = time.perf_counter()
        do(engine, QUICK)
        print(f"new column: {(time.perf_counter() - start) * 1000:.0f} ms")
