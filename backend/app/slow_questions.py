"""Write a line into the log for each question that takes too long (lesson 47)."""

import logging
import time

from sqlalchemy import Connection, Engine, event
from sqlalchemy.engine.interfaces import (
    DBAPICursor,
    ExceptionContext,
    ExecutionContext,
)

logger = logging.getLogger("library.slow")

SLOW_SECONDS = 0.5
STARTED = "library_started"  # our note on the connection


def report_slow(engine: Engine, limit: float = SLOW_SECONDS) -> None:
    def begin(
        connection: Connection,
        cursor: DBAPICursor,
        command: str,
        values: object,
        context: ExecutionContext | None,
        many: bool,
    ) -> None:
        connection.info[STARTED] = time.perf_counter()

    def report(connection: Connection, command: str | None) -> None:
        started = connection.info.pop(STARTED, None)
        if started is None:
            return
        needed = time.perf_counter() - started
        if needed > limit:
            # Only the command. The values may be private.
            logger.warning("%.0f ms: %s", needed * 1000, command)

    def end(
        connection: Connection,
        cursor: DBAPICursor,
        command: str,
        values: object,
        context: ExecutionContext | None,
        many: bool,
    ) -> None:
        report(connection, command)

    def failed(error: ExceptionContext) -> None:
        # A question that a time limit has stopped comes here, and not to "end".
        if error.connection is not None:
            report(error.connection, error.statement)

    event.listen(engine, "before_cursor_execute", begin)
    event.listen(engine, "after_cursor_execute", end)
    event.listen(engine, "handle_error", failed)
