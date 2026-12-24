"""Step 2: DO NOT USE IN PRODUCTION. Two mistakes that need no bug in one program."""

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_38_isolation.library import Book, Librarian, fill, open_session

ON_DUTY = select(func.count()).where(Librarian.on_duty)


def report(engine: Engine, level: str) -> tuple[int, int]:
    """Count all copies, and then the copies of each book. Meanwhile, two arrive."""
    with open_session(engine, level) as session:
        total = session.scalar(select(func.sum(Book.copies)))
        with Session(engine) as other:
            other.get_one(Book, 1).copies += 2
            other.commit()
        single = session.scalars(select(Book.copies)).all()
        return total, sum(single)


def go_home(session: Session, name: str) -> bool:
    """You may go home if somebody else is on duty."""
    if session.scalar(ON_DUTY) < 2:
        return False
    me = select(Librarian).where(Librarian.name == name)
    session.scalars(me).one().on_duty = False
    return True


def both_go_home(engine: Engine, level: str) -> int:
    """Both ask at the same moment. Return how many are still on duty."""
    with open_session(engine, level) as asha, open_session(engine, level) as ravi:
        go_home(asha, "Asha")
        go_home(ravi, "Ravi")
        asha.commit()
        ravi.commit()
    with Session(engine) as session:
        return session.scalar(ON_DUTY)


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("total and sum of the list:", report(engine, "READ COMMITTED"))
        print("still on duty:", both_go_home(engine, "READ COMMITTED"))
