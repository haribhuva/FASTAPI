# Lesson 30: Solutions

## Easy

1. nothing
2. nothing
3. `INSERT`
4. nothing
5. `UPDATE`, and then the commit
6. `SELECT`, because the commit has expired the book
7. nothing. The last `SELECT` has read the whole row again

```python
import tempfile

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library
from lessons.lesson_30_flush.step1_works import show

with tempfile.TemporaryDirectory() as folder:
    engine = open_library(folder)
    commands = listen(engine)
    with Session(engine) as session:
        book = Book(title="Kim", author="Rudyard Kipling")
        show("1", commands)
        session.add(book)
        show("2", commands)
        session.flush()
        show("3", commands)
        book.copies = 4
        show("4", commands)
        session.commit()
        show("5", commands)
        print(book.title)
        show("6", commands)
        print(book.author)
        show("7", commands)
    engine.dispose()
```

## Medium

`my_first_loan.py`:

```python
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book, Loan


def add_and_lend(session: Session, title: str, author: str, member: str) -> int:
    book = Book(title=title, author=author)
    session.add(book)
    session.flush()  # now the book has its number
    session.add(Loan(book_id=book.id, member=member))
    return book.id
```

`test_my_first_loan.py`:

```python
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book, Loan
from lessons.lesson_29_identity.library import open_library
from lessons.lesson_30_flush.my_first_loan import add_and_lend


def test_both_are_saved(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        number = add_and_lend(session, "Kim", "Rudyard Kipling", "Asha")
        session.commit()
    with Session(engine) as session:
        assert session.get(Book, number).title == "Kim"
        assert session.scalars(select(Loan.book_id)).all() == [number]
    engine.dispose()


def test_neither_is_saved(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        number = add_and_lend(session, "Kim", "Rudyard Kipling", "Asha")
        session.rollback()
    with Session(engine) as session:
        assert session.get(Book, number) is None
        assert session.scalars(select(Loan)).all() == []
    engine.dispose()
```

## Hard

1. The test must **read** an attribute of the returned book. The function itself never fails:

```python
from pathlib import Path

import pytest
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.orm.exc import DetachedInstanceError

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import open_library


def rename(new_session: sessionmaker[Session], book_id: int, title: str) -> Book:
    with new_session() as session:
        book = session.get(Book, book_id)
        book.title = title
        session.commit()
        return book


def test_the_error(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    book = rename(sessionmaker(engine), 1, "Dune Messiah")
    with pytest.raises(DetachedInstanceError):
        print(book.title)
    engine.dispose()


def test_the_repair(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    book = rename(sessionmaker(engine, expire_on_commit=False), 1, "Dune Messiah")
    assert book.title == "Dune Messiah"
    engine.dispose()
```

2. Either make the factory with `expire_on_commit=False`. Or call `session.refresh(book)` after the commit, and before the end of the `with`.
3. `expire_on_commit=False`. It needs no extra question, and it helps in every route. The object is used only for a moment, for the answer.

## Quiz

1. A flush sends the changes, but they can still be taken back, and others do not see them. A commit makes them final.
2. Otherwise the database would answer without knowing your latest changes.
3. The transaction is over. Others may change the row now, so the copy may be old.
4. With `session.flush()`.
5. It is slow, because each commit waits for the disk, and all objects are read again. And after an error, half of the work is done.
