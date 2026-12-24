# Lesson 52: Solutions

## Easy

1. 20.
2. After 10 seconds.
3. 20 + 60 × 2 = 140.
4. No. The bucket fills up more quickly than they empty it.

## Medium

`my_buckets.py`:

```python
from lessons.lesson_52_limits.step3_better import Buckets


class CostlyBuckets(Buckets):
    def take(self, visitor: str, tokens: float) -> float:
        if tokens > self.size:
            raise ValueError("This can never work, however long somebody waits")
        with self.lock:
            now = self.clock()
            there, since = self.buckets.pop(visitor, (float(self.size), now))
            there = min(self.size, there + (now - since) * self.each_second)
            allowed = there >= tokens
            self.buckets[visitor] = (there - tokens if allowed else there, now)
            if len(self.buckets) > self.most_visitors:
                self.buckets.pop(next(iter(self.buckets)))
            return 0.0 if allowed else (tokens - there) / self.each_second
```

`test_my_buckets.py`:

```python
import pytest

from lessons.lesson_52_limits.library import Clock
from lessons.lesson_52_limits.my_buckets import CostlyBuckets


def test_a_search_costs_five_tokens() -> None:
    clock = Clock()
    buckets = CostlyBuckets(size=10, each_second=1, clock=clock)
    assert buckets.take("asha", 5) == 0
    assert buckets.take("asha", 5) == 0
    assert buckets.take("asha", 5) == 5
    clock.move(5)
    assert buckets.take("asha", 5) == 0


def test_more_than_the_bucket_is_our_mistake() -> None:
    with pytest.raises(ValueError, match="never"):
        CostlyBuckets(size=10, each_second=1).take("asha", 11)
```

Nobody can ever have 11 tokens in a bucket for 10. A visitor would wait for ever. So it is a mistake in our program, and an error shows it at once.

## Hard

`my_seats.py`:

```python
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send


class Seats:
    def __init__(self, app: ASGIApp, most: int) -> None:
        self.app = app
        self.most = most
        self.taken: dict[str, int] = {}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        visitor = scope["client"][0] if scope.get("client") else "unknown"
        if self.taken.get(visitor, 0) >= self.most:
            answer = JSONResponse({"detail": "No free seat"}, status_code=429)
            await answer(scope, receive, send)
            return
        self.taken[visitor] = self.taken.get(visitor, 0) + 1
        try:
            await self.app(scope, receive, send)
        finally:
            self.taken[visitor] -= 1
            if self.taken[visitor] == 0:
                del self.taken[visitor]
```

`test_my_seats.py`:

```python
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_52_limits.my_seats import Seats


def test_only_three_are_inside() -> None:
    app = FastAPI()

    @app.get("/report")
    def report() -> None:
        time.sleep(0.2)

    @app.get("/broken")
    def broken() -> None:
        raise RuntimeError

    seats = Seats(app, most=3)
    client = TestClient(seats, raise_server_exceptions=False)
    with client, ThreadPoolExecutor(8) as pool:
        answers = pool.map(lambda _: client.get("/report").status_code, range(8))
        assert Counter(answers) == {200: 3, 429: 5}
        assert client.get("/broken").status_code == 500
    assert seats.taken == {}
```

No lock is needed. The middleware runs in the event loop, in one thread. Between looking and adding, there is no `await`, so nobody can come in between (lesson 13). In the test, `with client` keeps all requests in one event loop, as in a real server.

## Quiz

1. Five at the end of one minute, and five at the beginning of the next.
2. The visitor writes this header.
3. A visitor can leave it out, or write a wrong number. So the arriving bytes must be counted.
4. 413: the request is too large. 429: there are too many requests.
5. Each copy counts alone. So four times as many requests get through.
