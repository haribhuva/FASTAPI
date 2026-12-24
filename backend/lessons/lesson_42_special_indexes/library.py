"""Loans with a return day. Only one of a hundred books is still out."""

from sqlalchemy import Engine, text

from lessons.lesson_41_indexes.library import do

LOANS = 500_000


def fill(engine: Engine, loans: int = LOANS) -> None:
    do(
        engine,
        "CREATE TABLE loans (id serial PRIMARY KEY, book_id integer,"
        " member_id integer, due_on date, returned_on date)",
    )
    add_loans(engine, loans)
    tidy_up(engine)


def add_loans(engine: Engine, loans: int) -> None:
    command = (
        "INSERT INTO loans (book_id, member_id, due_on, returned_on)"
        " SELECT n * 7919 % 10000, n * 104729 % 50000,"
        " DATE '2016-01-01' + CAST(n % 3650 AS integer),"
        # Every hundredth loan gets no return day. The book is still out.
        " CASE WHEN n % 100 > 0 THEN DATE '2025-12-31' END"
        " FROM generate_series(1, CAST(:loans AS bigint)) AS n"
    )
    with engine.begin() as connection:
        connection.execute(text(command), {"loans": loans})


def tidy_up(engine: Engine) -> None:
    """Refresh the statistics, and note which pages everybody may see."""
    with engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text("VACUUM ANALYZE loans"))


def megabytes(engine: Engine, name: str) -> float:
    with engine.connect() as connection:
        size = connection.scalar(
            text("SELECT pg_relation_size(CAST(:name AS regclass))"), {"name": name}
        )
    return size / 1024 / 1024
