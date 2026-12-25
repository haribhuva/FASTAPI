"""Step 2: DO NOT USE IN PRODUCTION. A search in text, and two wrong questions."""

from lessons.lesson_76_logs_health import step1_works
from lessons.lesson_76_logs_health.library import VISITS, Copy, Database, Guard


def health_with_database(copy: Copy) -> bool:
    """The mistake: the app is called sick because somebody else is sick."""
    return copy.database.well


if __name__ == "__main__":
    lines = [step1_works.line(visit) for visit in VISITS]
    print("search for 500:")
    for line in lines:
        if "500" in line:
            print("  ", line)

    database = Database()
    copies = [Copy(database) for _ in range(4)]
    guard = Guard(copies, alive=step1_works.health, ready=step1_works.health)
    database.well = False
    print("always yes: copies that get visitors:", guard.look())

    guard = Guard(copies, alive=health_with_database, ready=health_with_database)
    for _ in range(10):
        guard.look()
    print("asks the database: starts of each copy:", [copy.starts for copy in copies])
