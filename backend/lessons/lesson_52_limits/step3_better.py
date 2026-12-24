"""Step 3: a bucket of tokens for each visitor, and a limit for the size of a body."""

import math
import time
from collections.abc import Callable
from threading import Lock

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from starlette.types import ASGIApp, Receive, Scope, Send

from lessons.lesson_52_limits.library import make_app


class Buckets:
    """Each visitor has a bucket. A request takes one token out of it.

    The bucket fills up again, a little every moment, but never above its size.
    """

    def __init__(
        self,
        size: int,
        each_second: float,
        clock: Callable[[], float] = time.monotonic,
        most_visitors: int = 10_000,
    ) -> None:
        self.size = size
        self.each_second = each_second
        self.clock = clock
        self.most_visitors = most_visitors
        self.buckets: dict[str, tuple[float, float]] = {}  # tokens, and when
        self.lock = Lock()

    def wait_for(self, visitor: str) -> float:
        """Take a token, and return 0. Or return how many seconds are missing."""
        with self.lock:
            now = self.clock()
            tokens, since = self.buckets.pop(visitor, (float(self.size), now))
            tokens = min(self.size, tokens + (now - since) * self.each_second)
            allowed = tokens >= 1
            # Put back at the end, so the first one has been quiet for longest.
            self.buckets[visitor] = (tokens - 1 if allowed else tokens, now)
            if len(self.buckets) > self.most_visitors:
                self.buckets.pop(next(iter(self.buckets)))
            return 0.0 if allowed else (1 - tokens) / self.each_second


class RateLimit:
    def __init__(self, app: ASGIApp, buckets: Buckets) -> None:
        self.app = app
        self.buckets = buckets

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            visitor = scope["client"][0] if scope.get("client") else "unknown"
            wait = self.buckets.wait_for(visitor)
            if wait > 0:
                answer = JSONResponse(
                    {"detail": "Too many requests"},
                    status_code=429,
                    headers={"Retry-After": str(math.ceil(wait))},
                )
                await answer(scope, receive, send)
                return
        await self.app(scope, receive, send)


def safe_app(buckets: Buckets) -> FastAPI:
    app = make_app(max_body_size=1_000_000)
    app.add_middleware(RateLimit, buckets=buckets)
    return app


if __name__ == "__main__":
    client = TestClient(safe_app(Buckets(size=5, each_second=1)))
    print([client.get("/books").status_code for _ in range(7)])
    print("Retry-After:", client.get("/books").headers["retry-after"])
    client = TestClient(safe_app(Buckets(size=5, each_second=1)))
    huge = b'{"text": "' + b"a" * 50_000_000 + b'"}'
    print("announced:", client.post("/reviews", content=huge).status_code)
    pieces = (b"a" * 100_000 for _ in range(500))
    print("in pieces:", client.post("/reviews", content=pieces).status_code)
    print("normal:", client.post("/reviews", json={"text": "Good"}).status_code)
