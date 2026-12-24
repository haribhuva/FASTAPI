"""Step 2: DO NOT USE IN PRODUCTION. Two that wait for each other, and a lost answer."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import count, fill
from lessons.lesson_39_last_copy.step3_better import lend_in_one_step
from lessons.lesson_40_idempotency.step1_works import copies, make_two_books, move


def opposite_ways(engine: Engine) -> list[str]:
    """Asha moves 1 to 2, and Ravi moves 2 to 1. Both hold their first book."""
    both_are_ready = Barrier(2)

    def one(source: int, target: int) -> str:
        with Session(engine) as session:
            try:
                move(session, source, target, pause=both_are_ready.wait)
            except OperationalError as error:
                return str(error.orig).splitlines()[0]
            return "moved"

    with ThreadPoolExecutor(2) as pool:
        return sorted(pool.map(one, [1, 2], [2, 1]), key=len)


def impatient_visitor(engine: Engine) -> None:
    """The loan is saved, but the answer gets lost on the way. So the app asks again."""
    for _ in range(2):
        with Session(engine) as session:
            lend_in_one_step(session, 1, member_id=1)


if __name__ == "__main__":
    with practice_database() as engine:
        with Session(engine) as session:
            make_two_books(session)
            for answer in opposite_ways(engine):
                print(answer)
            print("Dune and Emma:", copies(session))
    with practice_database() as engine:
        fill(engine, copies=5)
        impatient_visitor(engine)
        print("copies and loans:", count(engine))
