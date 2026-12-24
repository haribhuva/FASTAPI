"""Step 1: one table that consists of one smaller table for each month."""

from datetime import date

from sqlalchemy import Engine

from app.practice_database import practice_database
from lessons.lesson_48_partitioning.library import COLUMNS, do, fill, parts_touched

ONE_MONTH = """
    SELECT count(*) FROM visits
    WHERE visited_on >= '2024-05-01' AND visited_on < '2024-06-01'
"""


def next_month(month: date) -> date:
    if month.month == 12:
        return date(month.year + 1, 1, 1)
    return date(month.year, month.month + 1, 1)


def part_name(month: date) -> str:
    return f"visits_{month:%Y_%m}"


def add_month(engine: Engine, month: date) -> None:
    """The first day belongs to this part, and the last one to the next part."""
    do(
        engine,
        f"CREATE TABLE IF NOT EXISTS {part_name(month)} PARTITION OF visits"
        f" FOR VALUES FROM ('{month}') TO ('{next_month(month)}')",
    )


def create(engine: Engine, first: date, months: int) -> None:
    do(
        engine,
        f"CREATE TABLE visits ({COLUMNS}, PRIMARY KEY (id, visited_on))"
        " PARTITION BY RANGE (visited_on)",
    )
    month = first
    for _ in range(months):
        add_month(engine, month)
        month = next_month(month)


if __name__ == "__main__":
    with practice_database() as engine:
        create(engine, date(2023, 1, 1), months=36)
        fill(engine, "visits", visits=36_000)
        print("one month:", parts_touched(engine, ONE_MONTH))
