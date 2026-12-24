"""Many small saves, by one and by eight librarians, with both databases.

Run: uv run python -m lessons.lesson_36_postgres.measure
"""

import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sqlalchemy import Engine, create_engine, update
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_36_postgres.library import Base, Book

SAVES = 800


def save_often(engine: Engine, book_id: int, times: int) -> None:
    for number in range(times):
        with Session(engine) as session:
            change = update(Book).where(Book.id == book_id).values(copies=number + 1)
            session.execute(change)
            session.commit()


def saves_each_second(engine: Engine, librarians: int) -> float:
    each = SAVES // librarians
    start = time.perf_counter()
    with ThreadPoolExecutor(librarians) as pool:
        for book_id in range(1, librarians + 1):
            pool.submit(save_often, engine, book_id, each)
    return SAVES / (time.perf_counter() - start)


def measure(engine: Engine) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Book(title=f"Book {n}", copies=0) for n in range(8)])
        session.commit()
    for librarians in (1, 8):
        speed = saves_each_second(engine, librarians)
        name = engine.dialect.name
        print(f"{name:11} {librarians} at once {speed:7.0f} saves each second")


if __name__ == "__main__":
    # practice/ is on the disk. The usual temporary folder may be in memory.
    practice = Path("practice")
    practice.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=practice) as folder:
        file = Path(folder) / "library.db"
        engine = create_engine(f"sqlite:///{file}", connect_args={"timeout": 60})
        measure(engine)
        engine.dispose()
    with practice_database(pool_size=8) as engine:
        measure(engine)
