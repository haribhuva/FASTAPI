"""Step 1: an index that holds only the open loans."""

from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do, explain
from lessons.lesson_42_special_indexes.library import fill, megabytes

ALL_LOANS = "CREATE INDEX all_loans ON loans (due_on)"
OPEN_LOANS = "CREATE INDEX open_loans ON loans (due_on) WHERE returned_on IS NULL"
OVERDUE = (
    "SELECT * FROM loans WHERE returned_on IS NULL"
    " AND due_on BETWEEN '2016-01-01' AND '2016-03-31'"
)

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for name, command in {"all_loans": ALL_LOANS, "open_loans": OPEN_LOANS}.items():
            do(engine, command)
            print(f"{name:11}{megabytes(engine, name):6.2f} MB")
        report = "\n".join(explain(engine, OVERDUE))
        print("open_loans is used:", "Index Scan on open_loans" in report)
