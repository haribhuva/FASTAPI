# Lesson 15: Solutions

## Easy

1. The book, the member, and the promise that the library is open.
2. The member.
3. The book and the member.
4. Nothing from this list.

"Find the book" and "find the member" are shared. They are good dependencies.

## Medium

```python
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Shelves")

SHELVES = {"poetry": ["Kim"], "novels": ["Dune", "Emma"]}


def get_shelf(shelf_name: str) -> list[str]:
    if shelf_name not in SHELVES:
        raise HTTPException(status_code=404, detail="Shelf not found")
    return SHELVES[shelf_name]


Shelf = Annotated[list[str], Depends(get_shelf)]


@app.get("/shelves/{shelf_name}")
def show_shelf(shelf: Shelf) -> list[str]:
    return shelf


@app.get("/shelves/{shelf_name}/count")
def count_shelf(shelf: Shelf) -> dict[str, int]:
    return {"count": len(shelf)}
```

```bash
uv run uvicorn lessons.lesson_15_dependencies.my_shelves:app --reload
```

`/shelves/novels/count` gives `{"count":2}`. `/shelves/maps/count` gives 404.

## Hard

```python
from datetime import datetime
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Night work")


def get_hour() -> int:
    return datetime.now().hour


def check_night(hour: Annotated[int, Depends(get_hour)]) -> None:
    if hour >= 6:
        raise HTTPException(status_code=409, detail="Reminders are sent at night")


@app.post("/reminders", dependencies=[Depends(check_night)])
def send_reminders() -> dict[str, str]:
    return {"message": "The reminders are on their way"}
```

```python
from fastapi.testclient import TestClient

from lessons.lesson_15_dependencies.my_night import app, get_hour

client = TestClient(app)


def five() -> int:
    return 5


def six() -> int:
    return 6


def test_five_is_still_night() -> None:
    app.dependency_overrides[get_hour] = five
    response = client.post("/reminders")
    app.dependency_overrides.clear()
    assert response.status_code == 200


def test_six_is_too_late() -> None:
    app.dependency_overrides[get_hour] = six
    response = client.post("/reminders")
    app.dependency_overrides.clear()
    assert response.status_code == 409
```

```bash
uv run pytest lessons/lesson_15_dependencies/test_my_night.py
```

5 and 6 are at the border of the rule. If somebody writes `hour > 6` by mistake, the test with 6 fails. The tests with 3 and 15 would
still pass.

## Quiz

1. A function says what it needs, and somebody else hands it over.
2. We hand over the function itself, and FastAPI calls it for each request. With `get_book()`, Python would call it at once, while
   it reads the file. There is no `book_id` yet, so the program stops with a `TypeError`.
3. Once for each request.
4. When the function does not need its answer, only its check.
5. The replacement stays in the app. The next test would use it too, without knowing.
