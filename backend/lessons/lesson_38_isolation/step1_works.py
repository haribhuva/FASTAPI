"""Step 1: others see nothing of your work until you commit."""

from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_38_isolation.library import Book, fill

ALL_COPIES = select(func.sum(Book.copies))


def watch(engine: Engine) -> list[int]:
    """Asha moves a copy from Dune to Emma. Ravi counts all copies all the time."""
    seen = []
    with Session(engine) as asha, Session(engine) as ravi:
        asha.get_one(Book, 2).copies -= 1
        asha.flush()
        seen.append(ravi.scalar(ALL_COPIES))  # one copy is on its way
        asha.get_one(Book, 1).copies += 1
        asha.commit()
        seen.append(ravi.scalar(ALL_COPIES))
    return seen


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("Ravi counts:", watch(engine))
