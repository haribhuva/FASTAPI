"""Step 3: an index for the question. And three questions that cannot use it."""

from app.practice_database import practice_database
from lessons.lesson_41_indexes import questions
from lessons.lesson_41_indexes.library import do, explain, fill, way

ON_MEMBER = "CREATE INDEX on_member ON old_loans (member_id)"
MEMBER_THEN_DAY = "CREATE INDEX member_then_day ON old_loans (member_id, lent_on)"

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        do(engine, ON_MEMBER)
        print("\n".join(explain(engine, questions.ONE_MEMBER)))
        print()
        for name in ("CALCULATED", "IN_THE_MIDDLE", "NEARLY_ALL"):
            print(f"{name:14}", way(explain(engine, getattr(questions, name))))
        do(engine, "DROP INDEX on_member")
        do(engine, MEMBER_THEN_DAY)
        print(f"{'NEWEST':14}", way(explain(engine, questions.NEWEST)))
