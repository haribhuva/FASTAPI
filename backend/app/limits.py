"""Limits against greedy visitors: requests each second (lesson 52)."""

import math
import time
from collections.abc import Callable
from threading import Lock

from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send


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

    def forget(self) -> None:
        """Fill all buckets again. The tests need this."""
        with self.lock:
            self.buckets.clear()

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
                    {"code": "too_many_requests", "detail": "Please slow down"},
                    status_code=429,
                    headers={"Retry-After": str(math.ceil(wait))},
                )
                await answer(scope, receive, send)
                return
        await self.app(scope, receive, send)
