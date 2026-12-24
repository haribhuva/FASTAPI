"""Many visits, and a way to see how much memory a job needs."""

import multiprocessing
import sys
from collections.abc import Callable, Iterator

from sqlalchemy import URL, Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int]
    room: Mapped[str]


def new_visits(how_many: int) -> Iterator[dict]:
    """Make the facts one by one, as if they came from a file."""
    for number in range(how_many):
        yield {"member_id": number % 5_000, "room": f"Room {number % 30}"}


def _highest_memory() -> float:
    import resource  # exists on Linux and on a Mac, but not on Windows

    highest = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    # Linux counts in kilobytes, and a Mac in bytes.
    return highest / (1024 * 1024 if sys.platform == "darwin" else 1024)


def _measure(job: Callable[[Engine], object], url: URL, answers) -> None:  # noqa: ANN001
    engine = create_engine(url)
    with engine.connect():
        before = _highest_memory()
    result = job(engine)
    after = _highest_memory()
    engine.dispose()
    answers.put((result, after - before))


def megabytes_needed(
    job: Callable[[Engine], object], engine: Engine
) -> tuple[object, float]:
    """Run a job in a new process. Return its result, and how much memory it added."""
    # Each job gets a fresh process, because a process rarely gives memory back.
    fresh = multiprocessing.get_context("spawn")
    answers = fresh.Queue()
    process = fresh.Process(target=_measure, args=(job, engine.url, answers))
    process.start()
    answer = answers.get(timeout=60)
    process.join()
    return answer
