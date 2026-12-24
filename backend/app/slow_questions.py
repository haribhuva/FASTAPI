"""Write a line into the log for each question that takes too long (lesson 47)."""

import logging
import time

from sqlalchemy import Engine, event

logger = logging.getLogger("library.slow")

SLOW_SECONDS = 0.5


def report_slow(engine: Engine, limit: float = SLOW_SECONDS) -> None:
    def begin(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        context.started = time.perf_counter()

    def report(context, command: str) -> None:  # noqa: ANN001
        needed = time.perf_counter() - context.started
        if needed > limit:
            # Only the command. The values may be private.
            logger.warning("%.0f ms: %s", needed * 1000, command)

    def end(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        report(context, command)

    def failed(error) -> None:  # noqa: ANN001
        # A question that a time limit has stopped comes here, and not to "end".
        if hasattr(error.execution_context, "started"):
            report(error.execution_context, error.statement)

    event.listen(engine, "before_cursor_execute", begin)
    event.listen(engine, "after_cursor_execute", end)
    event.listen(engine, "handle_error", failed)
