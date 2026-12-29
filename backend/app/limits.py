"""Limits against greedy visitors (lesson 52), and against guessing (lesson 65).

With Redis, all copies of the app count together (lesson 82).
"""

import hashlib
import ipaddress
import math
import time
from collections.abc import Callable
from threading import Lock

from anyio import CapacityLimiter, to_thread
from fastapi.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

from app.cache import Cache

# Redis runs a script from start to end, and nobody can come in between.
# It uses the clock of Redis, because the copies may have different clocks.
TAKE = """
local time = redis.call('TIME')
local now = time[1] + time[2] / 1000000
local size, each_second = tonumber(ARGV[1]), tonumber(ARGV[2])
local old = redis.call('HMGET', KEYS[1], 'tokens', 'since')
local tokens = tonumber(old[1]) or size
local since = tonumber(old[2]) or now
tokens = math.min(size, tokens + (now - since) * each_second)
local wait = 0
if tokens >= 1 then
  tokens = tokens - 1
else
  wait = (1 - tokens) / each_second
end
redis.call('HSET', KEYS[1], 'tokens', tokens, 'since', now)
redis.call('EXPIRE', KEYS[1], math.ceil(size / each_second))
return tostring(wait)
"""
GIVE_BACK = """
if redis.call('EXISTS', KEYS[1]) == 1 then
  redis.call('HINCRBYFLOAT', KEYS[1], 'tokens', 1)
end
return 1
"""


class Buckets:
    """Each visitor has a bucket. A request takes one token out of it.

    The bucket fills up again, a little every moment, but never above its size.

    With a name, the buckets are in Redis. If Redis does not answer, this copy of
    the app counts alone, in its own memory.
    """

    def __init__(
        self,
        size: int,
        each_second: float,
        clock: Callable[[], float] = time.monotonic,
        most_visitors: int = 10_000,
        shared: Cache | None = None,
        name: str = "",
    ) -> None:
        self.size = size
        self.each_second = each_second
        self.clock = clock
        self.most_visitors = most_visitors
        self.shared = shared or Cache(None)
        self.name = name
        self.buckets: dict[str, tuple[float, float]] = {}  # tokens, and when
        self.lock = Lock()

    def key(self, visitor: str) -> str:
        """A fingerprint, so that no email address stands in Redis."""
        mark = hashlib.sha256(visitor.encode()).hexdigest()
        return f"{self.shared.prefix}bucket:{self.name}:{mark}"

    def forget(self) -> None:
        """Fill all buckets in the memory again. The tests need this."""
        with self.lock:
            self.buckets.clear()

    def wait_for(self, visitor: str) -> float:
        """Take a token, and return 0. Or return how many seconds are missing."""
        numbers = (self.size, self.each_second)
        wait = self.shared.try_redis(
            lambda redis: redis.eval(TAKE, 1, self.key(visitor), *numbers)
        )
        if wait is not None:
            return float(wait)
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
        self.shared.try_redis(lambda redis: redis.eval(GIVE_BACK, 1, self.key(visitor)))
        with self.lock:
            if visitor in self.buckets:
                tokens, since = self.buckets[visitor]
                self.buckets[visitor] = (min(self.size, tokens + 1), since)

    def refill(self, visitor: str) -> None:
        """A full bucket again. Nobody we remember has a full one."""
        self.shared.try_redis(lambda redis: redis.delete(self.key(visitor)))
        with self.lock:
            self.buckets.pop(visitor, None)


def one_visitor(address: str) -> str:
    """With IPv6, one home has billions of addresses. Count the whole home as one."""
    try:
        number = ipaddress.ip_address(address)
    except ValueError:
        return address
    if isinstance(number, ipaddress.IPv4Address):
        return address
    if number.ipv4_mapped:  # an IPv4 visitor, written in the IPv6 way
        return str(number.ipv4_mapped)
    return str(ipaddress.ip_network((address, 64), strict=False))


class LoginGuard:
    """Slow down who guesses passwords, without closing the account of the owner."""

    def __init__(
        self,
        clock: Callable[[], float] = time.monotonic,
        shared: Cache | None = None,
    ) -> None:
        # One address against one account: 5 tries, and then one each minute.
        self.pairs = Buckets(5, 1 / 60, clock, shared=shared, name="pair")
        # One address against all accounts: 20 tries, and then one in 10 seconds.
        self.addresses = Buckets(20, 1 / 10, clock, shared=shared, name="login")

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
        # Own threads. If all others wait for the database, we can still say no.
        self.threads = CapacityLimiter(10)

    async def ask(self, visitor: str) -> float:
        if self.buckets.shared.client is None:
            return self.buckets.wait_for(visitor)
        # Redis is on the network, so the event loop must not wait for it (lesson 19).
        return await to_thread.run_sync(
            self.buckets.wait_for, visitor, limiter=self.threads
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http":
            client = scope.get("client")
            visitor = one_visitor(client[0]) if client else "unknown"
            wait = await self.ask(visitor)
            if wait > 0:
                answer = JSONResponse(
                    {"code": "too_many_requests", "detail": "Please slow down"},
                    status_code=429,
                    headers={"Retry-After": str(math.ceil(wait))},
                )
                await answer(scope, receive, send)
                return
        await self.app(scope, receive, send)
