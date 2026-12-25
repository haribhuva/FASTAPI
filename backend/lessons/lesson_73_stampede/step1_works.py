"""Step 1: the cache of lesson 72, with visitors who come one after another."""

from lessons.lesson_73_stampede.library import Database, Memory


def best_books(memory: Memory, database: Database, seconds: float = 60) -> str:
    found = memory.get("best")
    if found is not None:
        return found
    answer = database.best_books()
    memory.set("best", answer, seconds)
    return answer


if __name__ == "__main__":
    memory, database = Memory(), Database()
    for _ in range(50):
        best_books(memory, database)
    print("50 visitors, one after another. Questions:", database.asked)
