"""Step 2: DO NOT USE IN PRODUCTION. Two changes that stop the library."""

import threading
import time

from sqlalchemy import Engine, text

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do
from lessons.lesson_43_safe_changes.library import READ, fill, visitors

INDEX = "CREATE INDEX on_title ON books (title)"
REWRITE = "ALTER TABLE books ADD COLUMN card text DEFAULT gen_random_uuid()::text"
SMALL_CHANGE = "ALTER TABLE books ADD COLUMN shelf text"


def change_during_a_report(engine: Engine, change: str, report: float = 1.5) -> float:
    """Somebody reads for a long time, then comes the change, and then a visitor."""
    with engine.connect() as slow_reader:
        slow_reader.execute(text(READ))  # the transaction stays open
        changer = threading.Thread(target=do, args=(engine, change))
        changer.start()
        time.sleep(0.2)
        # Timer: calls a function after some seconds, in another thread.
        timer = threading.Timer(report, slow_reader.commit)
        timer.start()
        start = time.perf_counter()
        do(engine, READ)
        waited = time.perf_counter() - start
        changer.join()
        timer.join()
    return waited


if __name__ == "__main__":
    for name, change in {"index": INDEX, "rewrite": REWRITE}.items():
        with practice_database() as engine:
            fill(engine)
            with visitors(engine) as both:
                start = time.perf_counter()
                do(engine, change)
                print(f"{name:8} {time.perf_counter() - start:.2f} s in all")
            for kind, visitor in both.items():
                print(f"{name:8} longest wait to {kind:6}{visitor.longest:6.2f} s")
    with practice_database() as engine:
        fill(engine, 1_000)
        waited = change_during_a_report(engine, SMALL_CHANGE)
        print(f"a reader behind a waiting change: {waited:.2f} s")
