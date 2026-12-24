# Lesson 8: Solutions

## Easy and medium

Add these to the end of `my_api.py`:

```python
@app.get("/hours")
def opening_hours() -> dict[str, str]:
    """Show when the library is open."""
    return {"opens": "09:00", "closes": "18:00"}


@app.get("/books/count")
def count_books() -> dict[str, int]:
    """Show how many books we have."""
    return {"count": len(BOOKS)}
```

The hint is `dict[str, int]`: text labels, and whole numbers as values.

With the wrong hint, `-> list[str]`, the visitor sees `Internal Server Error` with status 500. The
terminal shows a `ResponseValidationError` that says `Input should be a valid list`. You promised one
thing and gave another, and FastAPI noticed.

## Hard

```python
from fastapi.testclient import TestClient

from lessons.lesson_08_first_api.my_api import app

client = TestClient(app)


def test_the_hours_are_shown() -> None:
    response = client.get("/hours")
    assert response.status_code == 200
    assert response.json() == {"opens": "09:00", "closes": "18:00"}


def test_the_count_matches_the_list() -> None:
    books = client.get("/books").json()
    assert client.get("/books/count").json() == {"count": len(books)}


def test_an_unknown_address_gives_404() -> None:
    assert client.get("/nothing").status_code == 404
```

Without `return` and without the type hint, `/hours` answers `null` with status 200. The first
`assert` passes. Only the second one, about the content, catches the mistake.

The second test compares two answers instead of typing 2. It keeps working when the library buys more
books.

## Quiz

1. Uvicorn listens on a port and carries requests and responses. FastAPI finds the right function,
   runs it, and turns the answer into JSON.
2. "When somebody asks `GET /books`, use the function below."
3. The first one. The other can never be reached.
4. A 500 is honest. It says that something is wrong, so somebody repairs it. A false 200 hides the
   problem.
5. From your code: the decorators, the type hints and the notes in `"""`.
