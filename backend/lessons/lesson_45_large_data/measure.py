"""Different ways to bring many rows in, and to read them.

Run: uv run python -m lessons.lesson_45_large_data.measure
"""

import time
from collections.abc import Callable

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_45_large_data.library import (
    Base,
    Visit,
    megabytes_needed,
    new_visits,
)
from lessons.lesson_45_large_data.step2_breaks import count_room_7_with_all
from lessons.lesson_45_large_data.step3_better import (
    copy_in,
    count_room_7_in_batches,
    count_room_7_in_the_database,
    insert_in_batches,
)


def one_commit_each(engine: Engine, how_many: int) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        for facts in new_visits(how_many):
            session.add(Visit(**facts))
            session.commit()


def objects(engine: Engine, how_many: int) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Visit(**facts) for facts in new_visits(how_many)])
        session.commit()


def rows_each_second(way: Callable[[Engine, int], None], how_many: int) -> float:
    with practice_database() as engine, engine.connect():
        start = time.perf_counter()
        way(engine, how_many)
        return how_many / (time.perf_counter() - start)


JOBS = (
    count_room_7_with_all,
    count_room_7_in_batches,
    count_room_7_in_the_database,
)

if __name__ == "__main__":
    with practice_database() as engine:
        copy_in(engine, 200_000)
        # Memory comes first: on Linux, a new process begins with the highest
        # amount of its parent. So this program must still be small here.
        memory = {job: megabytes_needed(job, engine)[1] for job in JOBS}
        for job in JOBS:
            start = time.perf_counter()
            job(engine)
            needed = time.perf_counter() - start
            print(f"{job.__name__:29}{needed:6.2f} s {memory[job]:5.0f} MB")

    ways = {one_commit_each: 500, objects: 50_000}
    ways |= {insert_in_batches: 50_000, copy_in: 50_000}
    for way, how_many in ways.items():
        speed = rows_each_second(way, how_many)
        print(f"{way.__name__:18}{how_many:7} rows, {speed:8,.0f} each second")
