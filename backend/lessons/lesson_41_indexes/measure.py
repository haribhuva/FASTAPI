"""Three questions with no index, one index, and an index on two columns.

Run: uv run python -m lessons.lesson_41_indexes.measure
"""

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do, explain, fill, milliseconds, way
from lessons.lesson_41_indexes.questions import NEWEST, ONE_DAY, ONE_MEMBER
from lessons.lesson_41_indexes.step3_better import MEMBER_THEN_DAY, ON_MEMBER

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for title, command in {
            "no index": "SELECT 1",
            "member": ON_MEMBER,
            "member, day": "DROP INDEX on_member;" + MEMBER_THEN_DAY,
        }.items():
            do(engine, command)
            print(title)
            for name, question in {
                "one member": ONE_MEMBER,
                "newest five": NEWEST,
                "one day": ONE_DAY,
            }.items():
                needed = milliseconds(engine, question)
                print(f"   {name:12}{needed:7.2f} ms  {way(explain(engine, question))}")
