"""Step 1: at most five requests in each minute, counted in windows of a minute."""

import time
from collections.abc import Callable


class FixedWindow:
    """Count the requests of each visitor in the current minute."""

    def __init__(
        self, limit: int, seconds: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self.limit = limit
        self.seconds = seconds
        self.clock = clock
        self.counts: dict[tuple[str, int], int] = {}

    def allow(self, visitor: str) -> bool:
        window = int(self.clock() // self.seconds)
        key = (visitor, window)
        self.counts[key] = self.counts.get(key, 0) + 1
        return self.counts[key] <= self.limit


if __name__ == "__main__":
    limiter = FixedWindow(limit=5, seconds=60)
    print("Asha:", [limiter.allow("asha") for _ in range(7)])
    print("Ben: ", limiter.allow("ben"))
