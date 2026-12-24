"""Visits to the reading rooms, for three years."""

import re
import time
from datetime import date

from sqlalchemy import Engine, text

FIRST_DAY = date(2023, 1, 1)
DAYS = 1_096  # 2023, 2024 and 2025. 2024 has one day more.
COLUMNS = "id bigint NOT NULL, visited_on date NOT NULL, member_id integer NOT NULL"


def do(engine: Engine, *commands: str) -> None:
    with engine.begin() as connection:
        for command in commands:
            connection.execute(text(command))


def fill(engine: Engine, table: str, visits: int) -> None:
    """Spread the visits evenly over the three years, in the order of time."""
    do(
        engine,
        f"INSERT INTO {table} (id, visited_on, member_id)"
        f" SELECT n, DATE '{FIRST_DAY}' + CAST(n * {DAYS} / {visits} AS integer),"
        f" n * 7919 % 50000 + 1 "
        f" FROM generate_series(CAST(0 AS bigint), {visits} - 1) AS n",
    )
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text(f"VACUUM ANALYZE {table}"))


def parts_touched(engine: Engine, question: str) -> list[str]:
    """Return the names of the tables that PostgreSQL reads for this question."""
    with engine.connect() as connection:
        plan = connection.scalars(text("EXPLAIN " + question)).all()
    return sorted(set(re.findall(r"Scan.* on (visits\w*)", "\n".join(plan))))


def milliseconds(engine: Engine, command: str) -> float:
    """Run one command, and keep its changes."""
    with engine.begin() as connection:
        connection.execute(text("SET LOCAL max_parallel_workers_per_gather = 0"))
        start = time.perf_counter()
        connection.execute(text(command))
        connection.execute(text("COMMIT"))
        return (time.perf_counter() - start) * 1000
