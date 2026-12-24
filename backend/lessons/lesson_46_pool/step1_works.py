"""Step 1: thirty visitors share three connections."""

from sqlalchemy import Engine, text

from app.practice_database import practice_database
from lessons.lesson_46_pool.library import all_at_once


def short_visit(engine: Engine) -> None:
    with engine.connect() as connection:
        connection.execute(text("SELECT pg_sleep(0.02)"))


if __name__ == "__main__":
    with practice_database(pool_size=3, max_overflow=0, pool_timeout=1) as engine:
        answers, needed = all_at_once(engine, short_visit, visitors=30)
        print(dict(answers), f"after {needed:.2f} s")
        print(engine.pool.status())
