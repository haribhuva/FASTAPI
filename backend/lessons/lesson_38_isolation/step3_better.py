"""Step 3: choose a stricter level, and try again if the database says no."""

import random
import time
from collections.abc import Callable

from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_38_isolation.library import fill, open_session
from lessons.lesson_38_isolation.step2_breaks import both_go_home, go_home, report

SERIALIZATION_FAILURE = "40001"
DEADLOCK = "40P01"


def must_try_again(error: DBAPIError) -> bool:
    return getattr(error.orig, "sqlstate", None) in {SERIALIZATION_FAILURE, DEADLOCK}


def run_safely[Result](
    open_new: Callable[[], Session], job: Callable[[Session], Result], attempts: int = 5
) -> Result:
    """Run the whole job again, from its first question, if the database asks for it."""
    for attempt in range(1, attempts + 1):
        with open_new() as session:
            try:
                result = job(session)
                session.commit()
                return result
            except DBAPIError as error:
                if not must_try_again(error) or attempt == attempts:
                    raise
        # Wait a little, and not all for the same time, or they meet again.
        time.sleep(random.uniform(0, 0.01 * 2**attempt))
    raise AssertionError("not reached")


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("total and sum of the list:", report(engine, "REPEATABLE READ"))
        try:
            both_go_home(engine, "SERIALIZABLE")
        except DBAPIError as error:
            print("Ravi:", str(error.orig).splitlines()[0])

        def strict() -> Session:
            return open_session(engine, "SERIALIZABLE")

        print("Ravi tries again:", run_safely(strict, lambda s: go_home(s, "Ravi")))
