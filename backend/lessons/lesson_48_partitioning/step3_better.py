"""Step 3: make new parts early, and remove old ones in one go."""

from datetime import date

from sqlalchemy import Engine, inspect

from app.practice_database import practice_database
from lessons.lesson_48_partitioning.library import do
from lessons.lesson_48_partitioning.step1_works import (
    add_month,
    create,
    next_month,
    part_name,
)


def prepare(engine: Engine, today: date, ahead: int = 3) -> None:
    """Make the part of this month and the next ones. It may run every night."""
    month = today.replace(day=1)
    for _ in range(ahead + 1):
        add_month(engine, month)
        month = next_month(month)


def forget_before(engine: Engine, oldest: date) -> list[str]:
    """Remove all parts that are completely older than this month."""
    names = inspect(engine).get_table_names()
    old = [n for n in names if n.startswith("visits_") and n < part_name(oldest)]
    for name in sorted(old):
        do(engine, f"DROP TABLE {name}")
    return sorted(old)


if __name__ == "__main__":
    with practice_database() as engine:
        create(engine, date(2023, 1, 1), months=36)
        prepare(engine, today=date(2025, 12, 28))
        prepare(engine, today=date(2025, 12, 29))
        do(engine, "INSERT INTO visits VALUES (1, '2026-01-01', 7)")
        print("the new year has begun")
        gone = forget_before(engine, date(2023, 3, 1))
        print("removed:", gone)
