# Lesson 50: Solutions

## Easy

1. Then they can tell us the number, and we find their lines at once.
2. It is shorter than 8 characters, so it gets a new number.
3. Pure ASGI.

## Medium

`my_slow.py`:

```python
import logging
import time

from starlette.types import ASGIApp, Receive, Scope, Send

logger = logging.getLogger("library.visits")


class ReportSlow:
    def __init__(self, app: ASGIApp, limit: float) -> None:
        self.app = app
        self.limit = limit

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        start = time.perf_counter()
        try:
            await self.app(scope, receive, send)
        finally:
            needed = time.perf_counter() - start
            if needed > self.limit:
                logger.warning("slow: %r %.2f s", scope["path"], needed)
```

`test_my_slow.py`:

```python
import asyncio

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_50_request_ids.my_slow import ReportSlow

app = FastAPI()
app.add_middleware(ReportSlow, limit=0.05)


@app.get("/quick")
async def quick() -> None:
    pass


@app.get("/slow")
async def slow() -> None:
    await asyncio.sleep(0.1)


@app.get("/slow-and-broken")
async def broken() -> None:
    await asyncio.sleep(0.1)
    raise RuntimeError


@pytest.mark.parametrize(
    ("path", "reported"), [("/quick", 0), ("/slow", 1), ("/slow-and-broken", 1)]
)
def test_only_slow_visits(
    caplog: pytest.LogCaptureFixture, path: str, reported: int
) -> None:
    TestClient(app, raise_server_exceptions=False).get(path)
    lines = [r for r in caplog.records if r.name == "library.visits"]
    assert len(lines) == reported
```

## Hard

`test_my_numbers.py`:

```python
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_50_request_ids.step3_better import RequestFacts, request_id


def test_ten_visitors_keep_their_numbers() -> None:
    app = FastAPI()
    app.add_middleware(RequestFacts)

    @app.get("/")
    def my_number() -> str:
        time.sleep(0.1)
        return request_id.get()

    client = TestClient(app)
    numbers = [f"visitor-{n}" for n in range(10)]

    def ask(number: str) -> str:
        return client.get("/", headers={"X-Request-ID": number}).json()

    with client, ThreadPoolExecutor(10) as pool:
        assert list(pool.map(ask, numbers)) == numbers
```

With a global variable, the last visitor wins: while the others wait, each new request overwrites the number. Usually nine of ten answers are wrong.

## Quiz

1. A visitor sends text that looks like a line of our log.
2. The error flew past the lines after `await call_next(...)`. There was no `finally`.
3. The answer is sent in pieces through `send`. Only there can we see the status and add a header.
4. Each request has its own value, even if many run at the same time.
5. About 7 ms for each request.
