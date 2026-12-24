# Lesson 18: Solutions

## Easy

1. Import.
2. Start.
3. Request.
4. Start. Every request then uses the same list.
5. Request. Each visitor is different.

## Medium

`my_reviews.py`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/reviews", tags=["reviews"])

REVIEWS: list[str] = []


@router.get("")
def list_reviews() -> list[str]:
    return REVIEWS


@router.post("/{book_id}", status_code=201)
def add_review(book_id: int, text: str) -> dict[str, str]:
    REVIEWS.append(f"Book {book_id}: {text}")
    return {"message": "Thank you"}
```

`my_main.py`:

```python
from fastapi import FastAPI

from lessons.lesson_18_structure.my_reviews import router

app = FastAPI(title="Reviews")
app.include_router(router)
```

```bash
uv run uvicorn lessons.lesson_18_structure.my_main:app --reload
```

`my_main.py` imports `my_reviews.py`. The arrow goes from the main file to the part, and never back.

A long text does not belong in the query, because addresses are kept in logs and histories. A body with a model, as in lesson 10, would be better. We
used the query only to keep the exercise short.

## Hard

`my_counter.py`:

```python
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, FastAPI


def open_counter() -> Iterator[dict[str, int]]:
    counter = {"visits": 0}
    try:
        yield counter
    finally:
        print("visits today:", counter["visits"])


app = FastAPI(title="Counter")


@app.get("/")
def visit(
    counter: Annotated[dict[str, int], Depends(open_counter, scope="lifespan")],
) -> dict[str, int]:
    counter["visits"] += 1
    return {"visits": counter["visits"]}
```

`test_my_counter.py`:

```python
from fastapi.testclient import TestClient

from lessons.lesson_18_structure.my_counter import app


def test_visits_are_counted_while_the_app_runs() -> None:
    with TestClient(app) as client:
        assert client.get("/").json() == {"visits": 1}
        assert client.get("/").json() == {"visits": 2}


def test_a_new_start_begins_again() -> None:
    with TestClient(app) as client:
        assert client.get("/").json() == {"visits": 1}
```

```bash
uv run pytest lessons/lesson_18_structure/test_my_counter.py
uv run uvicorn lessons.lesson_18_structure.my_counter:app
```

Data in memory lives only as long as the app. After every restart it is gone. That is why Part C brings a database.

If many visitors came at the same moment, this counter could also lose some of them. Lesson 20 shows why.

## Quiz

1. The same beginning in every path of the group.
2. The first file is only half read when the second one asks for something from it.
3. Then every import opens it, also in a test or a small helper program.
4. You get a `DependencyScopeError`, because the app was never started.
5. Changing the inside while the outside stays the same. Tests show at once if the outside changed after all.
