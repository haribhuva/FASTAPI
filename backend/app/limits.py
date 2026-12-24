"""Limits against greedy visitors (lesson 52), and against guessing (lesson 65)."""

import ipaddress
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

    def give_back(self, visitor: str) -> None:
        """Put one token back. The visitor did nothing wrong."""
        with self.lock:
            if visitor in self.buckets:
                tokens, since = self.buckets[visitor]
                self.buckets[visitor] = (min(self.size, tokens + 1), since)

    def refill(self, visitor: str) -> None:
        """A full bucket again. Nobody we remember has a full one."""
        with self.lock:
            self.buckets.pop(visitor, None)


def one_visitor(address: str) -> str:
    """With IPv6, one home has billions of addresses. Count the whole home as one."""
    try:
        number = ipaddress.ip_address(address)
    except ValueError:
        return address
    if number.version == 4:
        return address
    if number.ipv4_mapped:  # an IPv4 visitor, written in the IPv6 way
        return str(number.ipv4_mapped)
    return str(ipaddress.ip_network((address, 64), strict=False))


class LoginGuard:
    """Slow down who guesses passwords, without closing the account of the owner."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        # One address against one account: 5 tries, and then one each minute.
        self.pairs = Buckets(5, 1 / 60, clock)
        # One address against all accounts: 20 tries, and then one in 10 seconds.
        self.addresses = Buckets(20, 1 / 10, clock)

    def wait_for(self, address: str, email: str) -> float:
        """Call this before the check, so that many requests at once do not slip by."""
        wait = self.pairs.wait_for(f"{address} {email}")
        return wait or self.addresses.wait_for(address)

    def was_right(self, address: str, email: str) -> None:
        self.pairs.refill(f"{address} {email}")
        self.addresses.give_back(address)

    def forget(self) -> None:
        self.pairs.forget()
        self.addresses.forget()


class RateLimit:
    def __init__(self, app: ASGIApp, buckets: Buckets) -> None:
        self.app = app
        self.buckets = buckets

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            client = scope.get("client")
            visitor = one_visitor(client[0]) if client else "unknown"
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
