"""Step 2: DO NOT USE IN PRODUCTION. Ten members, one copy, the same moment."""

from app.practice_database import practice_database
from lessons.lesson_39_last_copy.library import all_at_once, count, fill
from lessons.lesson_39_last_copy.step1_works import lend_simply

if __name__ == "__main__":
    with practice_database(pool_size=10) as engine:
        fill(engine, copies=1)
        print("heard yes:", all_at_once(engine, lend_simply, members=10))
        print("copies and loans:", count(engine))
