# Lesson 16: Solutions

## Easy

1. Yes.
2. No. It is only a value.
3. Yes.
4. No.
5. Yes.

## Medium

```python
from collections.abc import Iterator

from fastapi import Depends, FastAPI

app = FastAPI(title="Visitors")

INSIDE = {"count": 0}


def count_visitor() -> Iterator[None]:
    INSIDE["count"] += 1
    try:
        yield
    finally:
        INSIDE["count"] -= 1


@app.get("/desk", dependencies=[Depends(count_visitor)])
def show_desk() -> dict[str, int]:
    return {"inside": INSIDE["count"]}


@app.get("/broken", dependencies=[Depends(count_visitor)])
def broken() -> None:
    raise RuntimeError("this part is not ready")
```

```bash
uv run uvicorn lessons.lesson_16_yield_dependencies.my_visitors:app --reload
```

The answer is `{"inside":1}`, because you yourself are inside while you ask.

## Hard

```python
from fastapi.testclient import TestClient

from lessons.lesson_16_yield_dependencies.my_visitors import INSIDE, app

client = TestClient(app, raise_server_exceptions=False)


def test_an_error_does_not_leave_a_visitor_inside() -> None:
    assert client.get("/broken").status_code == 500
    assert INSIDE["count"] == 0
```

```bash
uv run pytest lessons/lesson_16_yield_dependencies/test_my_visitors.py
```

Without `try` and `finally`, the test fails with `assert 1 == 0`. One visitor is counted for ever.

## Quiz

1. After a good visit, the answer is sent first, unless you choose `scope="function"`. After an error, the cleanup comes first.
2. The `HTTPException` appears at the `yield` line. Python leaves the function there, and skips the lines after it.
3. If the taking fails, there is nothing to give back. Inside `try`, `finally` would try to return a key that we never had.
4. The real reason. The visitor gets a 500, and the terminal shows a different error, `Response not awaited`.
5. When the thing is scarce, the answer is sent slowly, and the answer no longer needs the thing.
