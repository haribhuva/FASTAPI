"""Step 2: DO NOT USE IN PRODUCTION. "More indexes are always better." """

import time

from sqlalchemy import Engine

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do
from lessons.lesson_42_special_indexes.library import add_loans, fill, megabytes

COLUMNS = [
    "book_id",
    "member_id",
    "due_on",
    "returned_on",
    "book_id, due_on",
    "member_id, due_on",
    "returned_on, due_on",
    "member_id, book_id",
]


def seconds_for_new_loans(engine: Engine, loans: int = 50_000) -> float:
    start = time.perf_counter()
    add_loans(engine, loans)
    return time.perf_counter() - start


if __name__ == "__main__":
    for how_many in (0, 2, 8):
        with practice_database() as engine:
            fill(engine, 200_000)
            space = 0.0
            for number, columns in enumerate(COLUMNS[:how_many]):
                do(engine, f"CREATE INDEX extra_{number} ON loans ({columns})")
                space += megabytes(engine, f"extra_{number}")
            needed = seconds_for_new_loans(engine)
            print(
                f"{how_many} extra indexes {needed:6.2f} s, {space:5.1f} MB of indexes"
            )
