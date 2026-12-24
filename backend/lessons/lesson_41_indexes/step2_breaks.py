"""Step 2: DO NOT USE IN PRODUCTION. Look for one member, without an index."""

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import explain, fill
from lessons.lesson_41_indexes.questions import ONE_MEMBER

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print("\n".join(explain(engine, ONE_MEMBER)))
