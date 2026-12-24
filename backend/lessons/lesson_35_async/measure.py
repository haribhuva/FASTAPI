"""The same small question, with a normal and with an asynchronous session.

Run: uv run python -m lessons.lesson_35_async.measure
"""

import asyncio
import tempfile
import time
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lessons.lesson_35_async.library import Book, open_library

QUESTIONS = 1_000


def normal(file: Path) -> float:
    engine = create_engine(f"sqlite:///{file}")
    new_session = sessionmaker(engine)
    start = time.perf_counter()
    for _ in range(QUESTIONS):
        with new_session() as session:
            session.get(Book, 1)
    needed = time.perf_counter() - start
    engine.dispose()
    return needed


async def asynchronous(folder: str) -> float:
    engine, new_session = await open_library(folder)
    start = time.perf_counter()
    for _ in range(QUESTIONS):
        async with new_session() as session:
            await session.get(Book, 1)
    needed = time.perf_counter() - start
    await engine.dispose()
    return needed


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        slow = asyncio.run(asynchronous(folder))
        quick = normal(Path(folder) / "library.db")
        # Seconds for 1,000 questions are the same number as ms for one.
        print(f"Session        {quick:6.2f} ms for one question")
        print(f"AsyncSession   {slow:6.2f} ms for one question")
