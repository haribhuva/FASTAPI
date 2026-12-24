"""One large table, or 36 parts?

Run: uv run python -m lessons.lesson_48_partitioning.measure
"""

from datetime import date

from app.practice_database import practice_database
from lessons.lesson_48_partitioning.library import COLUMNS, do, fill, milliseconds
from lessons.lesson_48_partitioning.step1_works import create

VISITS = 1_000_000
QUESTIONS = {
    "count one month": "SELECT count(member_id) FROM {} WHERE visited_on"
    " >= '2024-05-01' AND visited_on < '2024-06-01'",
    "one member": "SELECT * FROM {} WHERE member_id = 7",
}

if __name__ == "__main__":
    with practice_database() as engine:
        do(engine, f"CREATE TABLE one_table ({COLUMNS}, PRIMARY KEY (id, visited_on))")
        create(engine, date(2023, 1, 1), months=36)
        for table in ("one_table", "visits"):
            fill(engine, table, VISITS)
            do(engine, f"CREATE INDEX ON {table} (visited_on)")
            do(engine, f"CREATE INDEX ON {table} (member_id)")
        for name, question in QUESTIONS.items():
            for table in ("one_table", "visits"):
                times = [milliseconds(engine, question.format(table)) for _ in range(9)]
                print(f"{name:16} {table:9} {sorted(times)[4]:7.2f} ms")
        old = "DELETE FROM one_table WHERE visited_on < '2023-02-01'"
        print(f"remove one month  one_table {milliseconds(engine, old):7.2f} ms")
        drop = "DROP TABLE visits_2023_01"
        print(f"remove one month  visits    {milliseconds(engine, drop):7.2f} ms")
