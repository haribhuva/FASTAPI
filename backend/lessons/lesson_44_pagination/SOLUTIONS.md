# Lesson 44: Solutions

## Easy

1. Cursor. New loans arrive all the time.
2. Offset, or no pages at all. It is a tiny list.
3. Cursor. With an offset, the last pages would take ages.
4. Offset. A cursor cannot jump.

## Medium

`my_reader.py`:

```python
from fastapi.testclient import TestClient


def all_books(client: TestClient) -> list[dict]:
    books, after = [], 0
    while True:
        page = client.get("/books", params={"limit": 2, "after": after}).json()
        if not page:
            return books
        books += page
        after = page[-1]["id"]
```

`test_my_reader.py`:

```python
from fastapi.testclient import TestClient

from app.conftest import client, engine, new_session  # noqa: F401
from lessons.lesson_44_pagination.my_reader import all_books


def test_every_book_comes_once(client: TestClient) -> None:  # noqa: F811
    for number in range(4):
        book = {"title": f"Book {number}", "author": "Somebody", "pages": 100}
        client.post("/books", json=book)
    assert [book["id"] for book in all_books(client)] == [1, 2, 3, 4, 5, 6, 7]
```

(`# noqa: F811` tells Ruff that we use the same name twice on purpose.)

The empty page is the end. A number would be out of date a moment later anyway.

## Hard

`my_back.py`:

```python
from sqlalchemy import select, tuple_
from sqlalchemy.orm import Session

from lessons.lesson_44_pagination.library import Book, Page
from lessons.lesson_44_pagination.step3_better import read_cursor


def page_before(session: Session, cursor: str, size: int = 20) -> Page:
    question = (
        select(Book.id, Book.title)
        .where(tuple_(Book.title, Book.id) < read_cursor(cursor))
        .order_by(Book.title.desc(), Book.id.desc())
        .limit(size)
    )
    return session.execute(question).all()[::-1]
```

`test_my_back.py`:

```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_44_pagination.library import fill
from lessons.lesson_44_pagination.my_back import page_before
from lessons.lesson_44_pagination.step3_better import make_cursor, page_after


def test_there_and_back(postgres: Engine) -> None:
    fill(postgres, books=100)
    with Session(postgres) as session:
        _, cursor = page_after(session, size=5)
        second, cursor = page_after(session, cursor, size=5)
        third, _ = page_after(session, cursor, size=5)
        start = make_cursor(third[0].title, third[0].id)
        assert page_before(session, start, size=5) == second
```

`[::-1]` turns a list round. Without the turned order in the question, `LIMIT` would give you the **first** books of the library, and not those just before the cursor.

## Quiz

1. PostgreSQL must read all 100,000 entries, to count them.
2. A new book at the beginning pushed all others one place further.
3. Otherwise, rows with the same value can change places from page to page.
4. We ask for one row more than we show.
5. No. Everybody can unpack and change it, so we check it.
