"""An empty library with jobs in PostgreSQL, and a box that counts the letters."""

import time
from collections import Counter
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import UTC, datetime
from threading import Lock

from sqlalchemy.orm import Session, sessionmaker

from app import jobs
from app.database import Base
from app.models import Job
from app.practice_database import practice_database

Factory = sessionmaker[Session]


class LetterBox:
    """Stands for the mail service. It needs a moment for each letter."""

    def __init__(self, seconds: float = 0.02) -> None:
        self.seconds = seconds
        self.letters: Counter[int] = Counter()
        self.lock = Lock()

    def send(self, db: Session, facts: jobs.Facts) -> None:
        time.sleep(self.seconds)
        with self.lock:
            self.letters[facts["number"]] += 1

    def report(self) -> str:
        twice = sum(count > 1 for count in self.letters.values())
        return f"{self.letters.total()} letters, {twice} members got more than one"


@contextmanager
def practice_jobs(count: int) -> Iterator[Factory]:
    """Lend an empty database with some jobs in it."""
    with practice_database(pool_size=10) as engine:
        Base.metadata.create_all(engine)
        new_session = sessionmaker(engine, expire_on_commit=False)
        with new_session() as db:
            now = datetime.now(UTC)
            db.add_all(
                Job(kind="letter", facts={"number": number}, tries=0, run_at=now)
                for number in range(count)
            )
            db.commit()
        yield new_session


def work_until_empty(work_once: Callable[[], bool], workers: int) -> float:
    """Let several workers work at the same time. Return how long it took."""

    def worker(_: int) -> None:
        while work_once():
            pass

    start = time.perf_counter()
    with ThreadPoolExecutor(workers) as pool:
        list(pool.map(worker, range(workers)))
    return time.perf_counter() - start
