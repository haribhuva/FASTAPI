"""Step 3: an index that holds the whole answer, and a list of useless ones."""

from sqlalchemy import Engine, text

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do, explain, way
from lessons.lesson_42_special_indexes.library import fill

PLAIN = "CREATE INDEX plain ON loans (member_id)"
COVERING = "CREATE INDEX covering ON loans (member_id) INCLUDE (book_id, due_on)"
MY_LOANS = "SELECT book_id, due_on FROM loans WHERE member_id = 4711"

NEVER_USED = """
    SELECT indexrelname FROM pg_stat_user_indexes AS used
    JOIN pg_index USING (indexrelid)
    WHERE idx_scan = 0 AND NOT indisunique ORDER BY indexrelname
"""


def never_used(engine: Engine) -> list[str]:
    with engine.connect() as connection:
        return list(connection.scalars(text(NEVER_USED)))


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        do(engine, PLAIN)
        print("plain:   ", way(explain(engine, MY_LOANS)))
        do(engine, COVERING)
        report = explain(engine, MY_LOANS)
        print("covering:", way(report))
        print(next(line.strip() for line in report if "Heap Fetches" in line))
        do(engine, "CREATE INDEX just_in_case ON loans (book_id)")
        engine.dispose()  # A connection reports its numbers when it ends.
        print("never used:", never_used(engine))
