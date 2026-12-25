"""DO NOT USE IN PRODUCTION. The app as it was before this lesson, on a real day.

It has no index for the search, and lets everybody in at once.
"""

from sqlalchemy import Engine, text

from app.load_test import show
from lessons.lesson_100_load_test.library import (
    LARGE,
    practice_library,
    running_app,
    try_speed,
    warm_up,
)


def as_before(engine: Engine) -> None:
    with engine.begin() as connection:
        connection.execute(text("DROP INDEX ix_books_title_parts"))


def main() -> None:
    with practice_library(LARGE) as engine:
        as_before(engine)
        with running_app(engine, door=False):
            warm_up()
            show(try_speed(LARGE, 50, 6))


if __name__ == "__main__":
    main()
