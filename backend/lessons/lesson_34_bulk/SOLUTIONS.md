# Lesson 34: Solutions

## Easy

1. An object. It is one row.
2. One command. It is the same change for all.
3. The letters are sent one by one, in Python. The notes can be one command for all letters that were really sent.
4. One command.

## Medium

`my_rename.py`:

```python
from sqlalchemy import update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book


def rename_author(session: Session, old: str, new: str) -> int:
    change = update(Book).where(Book.author == old).values(author=new)
    changed = session.execute(change).rowcount
    session.commit()
    return changed
```

`test_my_rename.py`:

```python
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_34_bulk.library import open_library
from lessons.lesson_34_bulk.my_rename import rename_author


def test_all_books_get_the_new_name(tmp_path: Path) -> None:
    engine = open_library(tmp_path, 10)
    with Session(engine) as session:
        book = session.get_one(Book, 1)
        assert rename_author(session, "Jane Austen", "J. Austen") == 5
        assert book.author == "J. Austen"
        assert session.get_one(Book, 2).author == "Frank Herbert"
    engine.dispose()
```

A commit expires all objects, so the book is read again anyway. The danger is the time **between** the change and the commit. And with `expire_on_commit=False`, as in our app, the commit does not help either.

## Hard

```python
from pathlib import Path

import pytest
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_34_bulk.library import open_library


@pytest.mark.parametrize(("mode", "seen"), [("evaluate", 1), ("fetch", 7)])
def test_the_trap(tmp_path: Path, mode: str, seen: int) -> None:
    engine = open_library(tmp_path, 10)
    with Session(engine) as session, Session(engine) as visitor:
        book = session.get_one(Book, 2)
        visitor.get_one(Book, 2).copies = 50
        visitor.commit()
        change = update(Book).where(Book.copies > 10).values(copies=7)
        session.execute(change, execution_options={"synchronize_session": mode})
        assert book.copies == seen
        in_table = select(Book.copies).where(Book.id == 2)
        assert session.scalars(in_table).one() == 7
    engine.dispose()
```

## Quiz

1. An object whose values are older than those in the table.
2. The table is changed, but the objects in the Session are not told.
3. `"evaluate"` checks the condition with the values in Python, and these may be old. With `"fetch"`, the database reports the rows that it has really changed. (The new value in the object can still be wrong with both, if it is calculated from an old one.)
4. Only one command travels, and there are no objects to be corrected.
5. No. Only the rules in the table count.
