# Lesson 31: Solutions

## Easy

1. You get a 500. The book was never sent to the database, so it has no `id`. `PublicBook` needs one, and the answer cannot be built.
2. The answer is 201, with a number. But `GET /books` does not show the book. The flush sent it, and the end of the Session took it back.
3. The second one. The first is noticed at once. The second is a polite lie: everything looks right, and nothing is saved.

## Medium

At the end of `my_books.py`:

```python
@app.delete("/books/{book_id}", status_code=204)
def remove_book(book_id: BookId, db: Db) -> None:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(book)
    db.commit()
```

`test_my_books.py`, with the test for the hard exercise too:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lessons.lesson_31_db_fastapi.models import Base
from lessons.lesson_31_db_fastapi.my_books import app
from lessons.lesson_31_db_fastapi.step1_works import open_database


@pytest.fixture
def client(tmp_path: Path) -> Iterator[TestClient]:
    engine = create_engine(f"sqlite:///{tmp_path}/library.db")
    Base.metadata.create_all(engine)
    new_session = sessionmaker(engine, expire_on_commit=False)
    app.dependency_overrides[open_database] = lambda: new_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_a_removed_book_is_gone(client: TestClient) -> None:
    client.post("/books", json={"title": "Emma"})
    assert client.delete("/books/1").status_code == 204
    assert client.get("/books/1").status_code == 404


def test_a_missing_book_cannot_be_removed(client: TestClient) -> None:
    assert client.delete("/books/1").status_code == 404


def test_all_or_nothing(client: TestClient) -> None:
    client.post("/books", json={"title": "Emma"})
    many = [{"title": "Dune"}, {"title": "Kim"}, {"title": "Emma"}]
    assert client.post("/books/many", json=many).status_code == 409
    assert [book["title"] for book in client.get("/books").json()] == ["Emma"]
    assert client.post("/books/many", json=many[:2]).status_code == 201
    assert len(client.get("/books").json()) == 3
```

## Hard

```python
@app.post("/books/many", status_code=201, response_model=list[PublicBook])
def add_many_books(new_books: list[NewBook], db: Db) -> list[Book]:
    books = [Book(**new_book.model_dump()) for new_book in new_books]
    db.add_all(books)
    try:
        db.commit()
    except IntegrityError as error:
        raise HTTPException(409, "One of these titles is on the shelf") from error
    return books
```

One commit is enough, and it must be only one. All books are in the same transaction. If one is refused, none is saved.

In a real app, limit the length of the list too, for example with `Annotated[list[NewBook], Body(max_length=100)]`.

## Quiz

1. A request is one job. It needs fresh values, its errors must not disturb others, and a Session is not made for several threads at once.
2. The answer has already left. If the commit fails, the visitor believes something that is not true.
3. `NewBook` checks what comes in. `Book` is the row in the table. `PublicBook` chooses what goes out.
4. Two visitors could ask at the same moment, and both would hear "free". Only the table can decide for certain.
5. The lifespan starts with the `with`. After that, the real database would already be open.
