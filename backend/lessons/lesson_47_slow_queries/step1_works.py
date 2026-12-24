"""Step 1: let SQLAlchemy tell us about each slow question."""

import logging
import time

from sqlalchemy import Engine, event

from app.practice_database import practice_database
from lessons.lesson_47_slow_queries.library import a_normal_day, fill

logger = logging.getLogger("library.slow")


def report_slow(engine: Engine, limit: float) -> None:
    """Write a line into the log for each question that needs more seconds."""

    def begin(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        context.started = time.perf_counter()

    def end(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        needed = time.perf_counter() - context.started
        if needed > limit:
            # Only the command. The values may be private.
            logger.warning("%.0f ms: %s", needed * 1000, command)

    event.listen(engine, "before_cursor_execute", begin)
    event.listen(engine, "after_cursor_execute", end)


if __name__ == "__main__":
    logging.basicConfig(format="%(name)s %(message)s")
    with practice_database() as engine:
        fill(engine)
        report_slow(engine, limit=0.01)
        a_normal_day(engine)
