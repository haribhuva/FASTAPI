"""Step 3: many rows in and out, without holding them all at once."""

from itertools import batched

from sqlalchemy import Engine, func, insert, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_45_large_data.library import (
    Base,
    Visit,
    megabytes_needed,
    new_visits,
)


def insert_in_batches(engine: Engine, how_many: int, size: int = 5_000) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        for batch in batched(new_visits(how_many), size, strict=False):
            session.execute(insert(Visit), list(batch))
        session.commit()


def copy_in(engine: Engine, how_many: int) -> None:
    """Use COPY, PostgreSQL's own way for large amounts."""
    Base.metadata.create_all(engine)
    with engine.begin() as connection:
        # COPY is not a part of SQLAlchemy, so we ask for the driver's connection.
        cursor = connection.connection.cursor()
        with cursor.copy("COPY visits (member_id, room) FROM STDIN") as copy:
            for facts in new_visits(how_many):
                copy.write_row((facts["member_id"], facts["room"]))


def count_room_7_in_batches(engine: Engine) -> int:
    question = select(Visit).execution_options(yield_per=1_000)
    with Session(engine) as session:
        return sum(visit.room == "Room 7" for visit in session.scalars(question))


def count_room_7_in_the_database(engine: Engine) -> int:
    question = select(func.count()).where(Visit.room == "Room 7")
    with Session(engine) as session:
        return session.scalar(question)


if __name__ == "__main__":
    with practice_database() as engine:
        copy_in(engine, 200_000)
        for job in (count_room_7_in_batches, count_room_7_in_the_database):
            found, memory = megabytes_needed(job, engine)
            print(f"{job.__name__:29}{found} visits, {memory:.0f} MB of memory")
