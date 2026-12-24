"""Step 1: ask PostgreSQL how it finds one row by its number."""

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import explain, fill

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("\n".join(explain(engine, "SELECT * FROM old_loans WHERE id = 4711")))
