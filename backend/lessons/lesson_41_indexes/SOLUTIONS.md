# Lesson 41: Solutions

## Easy

1. Yes. The author comes first.
2. Not well. The title is the second column, so PostgreSQL must read the whole index, or the whole table.
3. Yes, very well. Inside one author, the titles are sorted already.
4. No. It holds `author`, and not the calculated value.
5. No. The `%` is at the beginning.

## Medium

`my_index.py`:

```python
from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do, explain, fill, milliseconds

QUESTION = (
    "SELECT count(*) FROM old_loans WHERE book_id = 42"
    " AND lent_on >= '2020-01-01' AND lent_on < '2021-01-01'"
)

if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        for command in (
            "SELECT 1",
            "CREATE INDEX good ON old_loans (book_id, lent_on)",
            "DROP INDEX good; CREATE INDEX turned ON old_loans (lent_on, book_id)",
        ):
            do(engine, command)
            print(command)
            print("  ", "\n   ".join(explain(engine, QUESTION)))
            print(f"   {milliseconds(engine, QUESTION):.2f} ms")
```

The book comes first: `(book_id, lent_on)`. We ask for **one** book, and for a **range** of days. In this order, all rows that we need stand next to each other. Turned round, the index is sorted by day. Then PostgreSQL must read all loans of the whole year, of all books, and pick out book 42. On our computer: 4 pages with the good order, 141 with the other one, and 3677 without an index.

The report says `Index Only Scan`. The next lesson explains it: the index alone was enough.

The rule: first the columns with `=`, and then the one with `<` or `>`.

## Hard

`my_model.py`:

```python
from datetime import date

from sqlalchemy import Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Visit(Base):
    __tablename__ = "visits"
    __table_args__ = (Index("ix_visits_member_day", "member_id", "day"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int]
    day: Mapped[date]
```

`test_my_model.py`:

```python
from datetime import date, timedelta

from sqlalchemy import Engine, insert, text
from sqlalchemy.orm import Session

from lessons.lesson_41_indexes.library import explain, way
from lessons.lesson_41_indexes.my_model import Base, Visit


def test_the_newest_visit_needs_no_full_scan(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)
    first = date(2026, 1, 1)
    rows = [
        {"member_id": n % 2_000, "day": first + timedelta(days=n % 300)}
        for n in range(20_000)
    ]
    with Session(postgres) as session:
        session.execute(insert(Visit), rows)
        session.execute(text("ANALYZE visits"))
        session.commit()
    newest = "SELECT * FROM visits WHERE member_id = 7 ORDER BY day DESC LIMIT 1"
    steps = way(explain(postgres, newest))
    assert "Index Scan" in steps
    assert "Seq Scan" not in steps
```

PostgreSQL chooses its way with **statistics**: how many rows are there, and how many different values? `ANALYZE` collects them. The server does it by itself too, but only some time later. Without them, it must guess, and may choose a bad way. (This small test passes without `ANALYZE` too. With other data, it may not.)

## Quiz

1. You can jump to the middle, and leave out half of it, again and again.
2. It reads the whole table from the beginning to the end.
3. A large `Rows Removed by Filter`, and few `rows` in the result.
4. Most of the rows fit, or the table is small, so reading everything is quicker. Or the question calculates with the column. Or there is a `%` at the beginning. Or the statistics are old.
5. No. You must make it yourself.
