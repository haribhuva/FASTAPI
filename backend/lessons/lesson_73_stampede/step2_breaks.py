"""Step 2: DO NOT USE IN PRODUCTION. The answer is gone, and 50 visitors come."""

from lessons.lesson_73_stampede.library import Database, Memory, crowd
from lessons.lesson_73_stampede.step1_works import best_books

if __name__ == "__main__":
    memory, database = Memory(), Database()
    waited = crowd(lambda: best_books(memory, database))
    print("50 visitors at the same moment. Questions:", database.asked)
    print(f"longest wait: {waited:.1f} s")
