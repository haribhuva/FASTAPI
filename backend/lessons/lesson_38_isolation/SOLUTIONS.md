# Lesson 38: Solutions

## Easy

1. D, durability
2. C, consistency
3. A, atomicity
4. I, isolation

## Medium

`my_report.py`:

```python
from collections.abc import Callable

from sqlalchemy import Engine, func, select

from lessons.lesson_38_isolation.library import Book, open_session


def my_report(
    engine: Engine, between: Callable[[], None] = lambda: None
) -> dict[str, int]:
    with open_session(engine, "REPEATABLE READ") as session:
        titles = session.scalar(select(func.count()).select_from(Book))
        between()
        copies = session.scalar(select(func.sum(Book.copies)))
        return {"titles": titles, "copies": copies}
```

`test_my_report.py`:

```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_38_isolation.library import Book, fill
from lessons.lesson_38_isolation.my_report import my_report


def test_both_numbers_belong_together(postgres: Engine) -> None:
    fill(postgres)

    def a_book_arrives() -> None:
        with Session(postgres) as session:
            session.add(Book(title="Kim", copies=10))
            session.commit()

    assert my_report(postgres, a_book_arrives) == {"titles": 2, "copies": 5}
    assert my_report(postgres) == {"titles": 3, "copies": 15}
```

One single question that asks for both numbers would also be right, even on the default level. Each command has one picture.

## Hard

```python
import pytest
from sqlalchemy import Engine, func, select
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from lessons.lesson_38_isolation.library import open_session
from lessons.lesson_38_isolation.step3_better import run_safely


class Base(DeclarativeBase):
    pass


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    member_id: Mapped[int]


HOW_MANY = select(func.count()).where(Loan.member_id == 1)


def borrow(session: Session, member_id: int) -> bool:
    question = select(func.count()).where(Loan.member_id == member_id)
    if session.scalar(question) >= 5:
        return False
    session.add(Loan(member_id=member_id))
    return True


@pytest.fixture
def library(postgres: Engine) -> Engine:
    Base.metadata.create_all(postgres)
    with Session(postgres) as session:
        session.add_all([Loan(member_id=1) for _ in range(4)])
        session.commit()
    return postgres


def test_the_default_level_allows_six(library: Engine) -> None:
    with Session(library) as first, Session(library) as second:
        assert borrow(first, 1) and borrow(second, 1)
        first.commit()
        second.commit()
        assert first.scalar(HOW_MANY) == 6


def test_serializable_allows_only_five(library: Engine) -> None:
    def strict() -> Session:
        return open_session(library, "SERIALIZABLE")

    with strict() as first, strict() as second:
        assert borrow(first, 1) and borrow(second, 1)
        first.commit()
        with pytest.raises(DBAPIError):
            second.commit()
    assert run_safely(strict, lambda session: borrow(session, 1)) is False
    with Session(library) as session:
        assert session.scalar(HOW_MANY) == 5
```

`REPEATABLE READ` stops you only if two transactions change the **same** row. Here each one adds a new row. Each counts on its own picture, and both see 4.

## Quiz

1. Everything that others have committed in the meantime.
2. One picture for the whole transaction, taken at its first command.
3. Each decision was based on a fact that the other one was just changing.
4. The decision was made with old answers. They must be read again.
5. If all wait for the same time, they meet again at the same moment.
