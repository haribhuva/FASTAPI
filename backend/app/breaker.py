"""Stop asking a helper that does not answer, and try again later (lesson 75)."""

import time
from collections.abc import Callable
from threading import Lock


class Breaker:
    """Like a fuse: after several failures in a row, nobody asks for a while.

    Then one single visitor may try. If it works, everybody may ask again.
    """

    def __init__(
        self,
        failures: int = 5,
        rest: float = 10,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.most_failures = failures
        self.rest = rest
        self.clock = clock
        self.failures = 0
        self.rest_until = 0.0
        self.lock = Lock()

    def may_ask(self) -> bool:
        with self.lock:
            if self.failures < self.most_failures:
                return True
            now = self.clock()
            if now < self.rest_until:
                return False
            # This visitor tries it for all. The others still get a no.
            self.rest_until = now + self.rest
            return True

    def worked(self) -> None:
        with self.lock:
            self.failures = 0

    def failed(self) -> bool:
        """Note a failure. Return True if this one has blown the fuse."""
        with self.lock:
            self.failures += 1
            self.rest_until = self.clock() + self.rest
            return self.failures == self.most_failures
