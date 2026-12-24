# Lesson 28: Solutions

## Easy

1. Rows. The list is only shown. For 50 books, objects would be fine too.
2. A number from the database, with `func.count()`.
3. An object: find it, change it, commit.
4. A number from the database: `GROUP BY` the author, put the largest number first, and take one row.

## Medium

`my_search.py`:

```python
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book


def titles_by(session: Session, author: str) -> list[str]:
    question = select(Book.title).where(Book.author == author).order_by(Book.title)
    return list(session.scalars(question))


def books_of_each_author(session: Session) -> dict[str, int]:
    question = select(Book.author, func.count()).group_by(Book.author)
    numbers = {}
    for author, number in session.execute(question):
        numbers[author] = number
    return numbers
```

`test_my_search.py`:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, make_engine
from lessons.lesson_28_core_orm.my_search import books_of_each_author, titles_by


@pytest.fixture
def session(tmp_path: Path) -> Iterator[Session]:
    engine = make_engine(tmp_path / "library.db")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Book(title="Persuasion", author="Jane Austen"))
        session.add(Book(title="Emma", author="Jane Austen"))
        session.add(Book(title="Dune", author="Frank Herbert"))
        session.commit()
        yield session
    engine.dispose()


def test_titles_are_in_order(session: Session) -> None:
    assert titles_by(session, "Jane Austen") == ["Emma", "Persuasion"]
    assert titles_by(session, "Nobody") == []


def test_each_author_is_counted(session: Session) -> None:
    assert books_of_each_author(session) == {"Frank Herbert": 1, "Jane Austen": 2}
```

`scalars` gives the first column of each row. That is right for one column. With two columns, use `execute`.

## Hard

`my_lending.py`:

```python
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book, Loan


def lend(session: Session, book_id: int, member: str) -> bool:
    book = session.get(Book, book_id)
    if book is None or book.copies == 0:
        return False
    book.copies -= 1
    session.add(Loan(book_id=book_id, member=member))
    return True
```

`test_my_lending.py`:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, make_engine
from lessons.lesson_28_core_orm.my_lending import lend


@pytest.fixture
def session(tmp_path: Path) -> Iterator[Session]:
    engine = make_engine(tmp_path / "library.db")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Book(title="Dune", author="Frank Herbert"))
        session.commit()
        yield session
    engine.dispose()


def test_the_last_copy_is_lent_once(session: Session) -> None:
    assert lend(session, 1, "Asha")
    session.commit()
    assert not lend(session, 1, "Ravi")
    assert not lend(session, 99, "Ravi")


def test_without_commit_nothing_is_saved(session: Session) -> None:
    assert lend(session, 1, "Asha")
    session.rollback()
    assert session.get(Book, 1).copies == 1
```

It is **not** safe for two members at once. Both Sessions can read "one copy" before either of them saves. The rule `copies >= 0` does not help: both write `copies = 0`, and that is allowed. In the end, there are two loans for one copy. The `UPDATE` from lesson 27 looks and changes in one step. Lesson 39 shows how to do this well with objects too.

## Quiz

1. Core builds SQL and gives rows. The ORM gives objects, and writes their changes back.
2. A Pydantic model checks data at the door of the API. A SQLAlchemy model describes a table.
3. An error in one Session stops only that request. And a Session is not made for several threads at once.
4. The Session writes an `UPDATE` for the changed columns.
5. All rows travel to Python, and each one becomes an object, only for one number. The database can add up itself.
