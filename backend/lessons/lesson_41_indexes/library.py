"""Half a million old loans, and a way to see how PostgreSQL finds a row."""

import re
import time

from sqlalchemy import Engine, text

LOANS = 500_000
MEMBERS = 50_000

# PostgreSQL may share a long question among several processes. We forbid that,
# so that the reports stay short, and the times belong to the same way.
ONE_PROCESS = "SET LOCAL max_parallel_workers_per_gather = 0"


def fill(engine: Engine, loans: int = LOANS, members: int = MEMBERS) -> None:
    """Let the database invent the rows itself. That is much quicker than Python."""
    with engine.begin() as connection:
        connection.execute(
            text(
                "CREATE TABLE old_loans (id serial PRIMARY KEY, book_id integer,"
                " member_id integer, lent_on date, note varchar)"
            )
        )
        connection.execute(
            text(
                "INSERT INTO old_loans (book_id, member_id, lent_on, note)"
                " SELECT n * 7919 % 10000 + 1, n * 104729 % :members + 1,"
                " DATE '2016-01-01' + CAST(n % 3650 AS integer), 'Loan ' || n"
                # generate_series counts from 1 to the number of loans.
                " FROM generate_series(1, CAST(:loans AS bigint)) AS n"
            ),
            {"loans": loans, "members": members},
        )
    refresh_statistics(engine)


def refresh_statistics(engine: Engine) -> None:
    """Tidy up the table, and collect facts about its values."""
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text("VACUUM ANALYZE old_loans"))


def do(engine: Engine, command: str) -> None:
    with engine.begin() as connection:
        connection.execute(text(command))


def explain(engine: Engine, question: str) -> list[str]:
    """Run the question, and return PostgreSQL's own report about it."""
    with engine.connect() as connection:
        connection.execute(text(ONE_PROCESS))
        report = connection.execute(text("EXPLAIN (ANALYZE, BUFFERS) " + question))
        return list(report.scalars())


def way(report: list[str]) -> str:
    """Return only the names of the steps, such as "Index Scan"."""
    steps = [
        re.sub(r"\s*(->)?\s*", "", line.split("  (cost")[0], count=1)
        for line in report
        if "(cost" in line
    ]
    return " < ".join(step.split(" using ")[0].split(" on ")[0] for step in steps)


def milliseconds(engine: Engine, question: str, times: int = 15) -> float:
    """Return the middle time of several runs."""
    needed = []
    with engine.connect() as connection:
        connection.execute(text(ONE_PROCESS))
        for _ in range(times):
            start = time.perf_counter()
            connection.execute(text(question)).all()
            needed.append((time.perf_counter() - start) * 1000)
    return sorted(needed)[times // 2]
