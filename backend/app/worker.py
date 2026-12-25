"""Does the jobs of the library, one after another (lesson 83).

Start it beside the app:  uv run python -m app.worker
"""

import logging
import signal
from contextlib import contextmanager
from datetime import UTC, datetime
from threading import Event
from time import monotonic

from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.clean_up import clean_up
from app.database import open_database
from app.jobs import work_once
from app.request_facts import set_up_logs
from app.settings import get_settings

logger = logging.getLogger("library.worker")

CLEAN_EVERY = 3600  # seconds


def work(new_session: sessionmaker[Session], stop: Event) -> None:
    """Work until somebody asks us to stop. A job that has begun is finished."""
    next_clean_up = float("-inf")
    while not stop.is_set():
        try:
            now = monotonic()
            if now >= next_clean_up:
                next_clean_up = now + CLEAN_EVERY  # also if it fails now
                clean_up(new_session, datetime.now(UTC))
            busy = work_once(new_session)
        except SQLAlchemyError as error:
            logger.error("the database does not answer: %s", type(error).__name__)
            stop.wait(5)
            continue
        if not busy:
            stop.wait(1)


def main() -> None:
    set_up_logs(get_settings().log_format)
    stop = Event()
    for name in (signal.SIGTERM, signal.SIGINT):
        signal.signal(name, lambda *_: stop.set())
    with contextmanager(open_database)() as new_session:
        logger.info("the worker is waiting for jobs")
        work(new_session, stop)
    logger.info("the worker has stopped")


if __name__ == "__main__":
    main()
