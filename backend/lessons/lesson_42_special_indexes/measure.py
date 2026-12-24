"""Three pairs: with an ordinary index, and with a special one.

Run: uv run python -m lessons.lesson_42_special_indexes.measure
"""

from sqlalchemy import Engine

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do, milliseconds
from lessons.lesson_42_special_indexes.library import fill, megabytes
from lessons.lesson_42_special_indexes.step1_works import ALL_LOANS, OPEN_LOANS, OVERDUE
from lessons.lesson_42_special_indexes.step3_better import COVERING, MY_LOANS, PLAIN

# 2,500 members have 25,000 loans. They lie everywhere in the table.
ONE_SCHOOL = "SELECT min(due_on) FROM loans WHERE member_id BETWEEN 1 AND 2500"


def compare(engine: Engine, title: str, question: str, indexes: dict[str, str]) -> None:
    print(title)
    print(f"   {'no index':11}{milliseconds(engine, question):7.2f} ms")
    for name, command in indexes.items():
        do(engine, command)
        needed, size = milliseconds(engine, question), megabytes(engine, name)
        print(f"   {name:11}{needed:7.2f} ms {size:6.2f} MB")
        do(engine, f"DROP INDEX {name}")


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        both = {"plain": PLAIN, "covering": COVERING}
        partial = {"all_loans": ALL_LOANS, "open_loans": OPEN_LOANS}
        compare(engine, "open loans of three months", OVERDUE, partial)
        compare(engine, "ten loans of one member", MY_LOANS, both)
        compare(engine, "25,000 loans of one school", ONE_SCHOOL, both)
        print(f"the table itself: {megabytes(engine, 'loans'):.2f} MB")
