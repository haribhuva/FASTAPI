"""Step 3: let PostgreSQL add up the time of each kind of question."""

from sqlalchemy import Engine, Row, text

from app.practice_database import practice_database
from lessons.lesson_47_slow_queries.library import a_normal_day, fill

TOP = text("""
    SELECT calls, total_exec_time AS total, mean_exec_time AS mean, query
    FROM pg_stat_statements
    JOIN pg_database ON pg_database.oid = dbid AND datname = current_database()
    WHERE query LIKE '%FROM books%'
    ORDER BY total_exec_time DESC
    LIMIT 3
""")


def start_counting(engine: Engine) -> bool:
    """Return False if the server was started without the extension."""
    with engine.connect() as connection:
        loaded = connection.scalar(text("SHOW shared_preload_libraries"))
        if "pg_stat_statements" not in loaded:
            return False
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS pg_stat_statements"))
        connection.commit()
        return True


def most_expensive(engine: Engine) -> list[Row]:
    with engine.connect() as connection:
        return list(connection.execute(TOP))


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        if not start_counting(engine):
            raise SystemExit("Start the server with pg_stat_statements. See README.")
        a_normal_day(engine)
        for row in most_expensive(engine):
            print(
                f"{row.calls:5} x {row.mean:6.2f} ms = {row.total:4.0f} ms  {row.query}"
            )
