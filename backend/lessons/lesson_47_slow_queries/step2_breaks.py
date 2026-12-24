"""Step 2: DO NOT USE IN PRODUCTION. A log with private values, and a blind spot."""

import time

from sqlalchemy import Engine, text

from app.practice_database import practice_database
from lessons.lesson_47_slow_queries.library import SLOW, SMALL, fill


def what_the_server_writes(engine: Engine) -> list[str]:
    """Let PostgreSQL log every command, and send us a copy of its log lines."""
    lines: list[str] = []

    def keep(notice) -> None:  # noqa: ANN001
        if "execute" in notice.message_primary:
            lines.extend([notice.message_primary, notice.message_detail])

    with engine.connect() as connection:
        connection.connection.driver_connection.add_notice_handler(keep)
        connection.execute(text("SET log_min_duration_statement = 0"))
        connection.execute(text("SET client_min_messages = log"))
        connection.execute(text("SELECT :email AS email"), {"email": "ana@example.com"})
        connection.execute(text("RESET client_min_messages"))
        connection.execute(text("RESET log_min_duration_statement"))
    return lines


def seconds(engine: Engine, question, all_values: list[dict]) -> float:  # noqa: ANN001
    start = time.perf_counter()
    with engine.connect() as connection:
        for values in all_values:
            connection.execute(question, values).all()
    return time.perf_counter() - start


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for line in what_the_server_writes(engine):
            print(line)
        once = seconds(engine, SLOW, [{"part": "%77%"}])
        often = seconds(engine, SMALL, [{"id": n} for n in range(1, 3_001)])
        print(f"the slow question, once: {once * 1000:.0f} ms")
        print(f"the small question, 3,000 times: {often * 1000:.0f} ms")
