"""Step 3: the same commands, sent to PostgreSQL."""

from app.practice_database import practice_database
from lessons.lesson_36_postgres.library import fill
from lessons.lesson_36_postgres.step2_breaks import try_commands, two_librarians

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        print(two_librarians(engine))
        for name, result in try_commands(engine).items():
            print(f"{name:26}{result}")
