# Lesson 42: Solutions

## Easy

1. No. There is no slow question yet.
2. Yes. It is read all the time and changed nearly never.
3. No. It would hold 99 of 100 rows, so it saves nothing.
4. Probably not. Each of the 5,000 rows would pay for a question that comes once a month.

## Medium

`my_shifts.py`:

```python
from datetime import datetime

from sqlalchemy import Index, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Shift(Base):
    __tablename__ = "shifts"
    __table_args__ = (
        Index(
            "one_open_shift",
            "librarian_id",
            unique=True,
            postgresql_where=text("ended_at IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    librarian_id: Mapped[int]
    ended_at: Mapped[datetime | None]
```

`test_my_shifts.py`:

```python
from datetime import datetime

import pytest
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from lessons.lesson_42_special_indexes.my_shifts import Base, Shift

EVENING = datetime(2026, 3, 1, 18, 0)


def test_only_one_open_shift(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)
    with Session(postgres) as session:
        for _ in range(2):
            session.add(Shift(librarian_id=1, ended_at=EVENING))
        session.add(Shift(librarian_id=1, ended_at=None))
        session.commit()
        session.add(Shift(librarian_id=1, ended_at=None))
        with pytest.raises(IntegrityError):
            session.commit()
```

Between looking and writing, somebody else can start a shift. That is the race of lesson 39. The index is checked by the database itself, so there is no gap.

## Hard

`my_cost.py`:

```python
from app.practice_database import practice_database
from lessons.lesson_41_indexes.library import do
from lessons.lesson_42_special_indexes.library import fill
from lessons.lesson_42_special_indexes.step1_works import OPEN_LOANS
from lessons.lesson_42_special_indexes.step2_breaks import seconds_for_new_loans
from lessons.lesson_42_special_indexes.step3_better import COVERING, PLAIN

if __name__ == "__main__":
    choices = {
        "none": "SELECT 1",
        "plain": PLAIN,
        "covering": COVERING,
        "partial": OPEN_LOANS,
    }
    for name, command in choices.items():
        with practice_database() as engine:
            fill(engine, 200_000)
            do(engine, command)
            runs = [seconds_for_new_loans(engine) for _ in range(5)]
            print(f"{name:9}{sorted(runs)[2]:6.2f} s")
```

On our computer: 0.41 s without an extra index, 0.72 s with the plain one, 0.74 s with the covering one, and 0.42 s with the partial one. The partial index costs nearly nothing, because only one of a hundred new loans has to be entered there.

## Quiz

1. Each new or changed row must be entered there too.
2. PostgreSQL cannot use the index, since some rows of the answer may be missing in it.
3. It puts more values into the index, without sorting by them. So the table may not be needed.
4. If the question touches many rows, needs few columns, and the table changes rarely.
5. No. First ask since when the server counts, whether a rare report needs it, and whether it is a rule (`UNIQUE`).
