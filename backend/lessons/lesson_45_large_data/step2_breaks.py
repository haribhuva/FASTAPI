"""Step 2: DO NOT USE IN PRODUCTION. Bring the whole table to your desk."""

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_45_large_data.library import Visit, megabytes_needed
from lessons.lesson_45_large_data.step3_better import copy_in

VISITS = 200_000


def count_room_7_with_all(engine: Engine) -> int:
    with Session(engine) as session:
        visits = session.scalars(select(Visit)).all()
        return sum(visit.room == "Room 7" for visit in visits)


if __name__ == "__main__":
    with practice_database() as engine:
        copy_in(engine, VISITS)
        found, memory = megabytes_needed(count_room_7_with_all, engine)
        print(f"room 7: {found} visits, {memory:.0f} MB of memory")
