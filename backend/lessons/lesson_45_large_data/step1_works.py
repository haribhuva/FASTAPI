"""Step 1: add 1,000 visits as objects, and read them again."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_45_large_data.library import Base, Visit, new_visits

if __name__ == "__main__":
    with practice_database() as engine:
        Base.metadata.create_all(engine)
        with Session(engine) as session:
            session.add_all([Visit(**facts) for facts in new_visits(1_000)])
            session.commit()
            visits = session.scalars(select(Visit)).all()
            print("visits:", len(visits))
