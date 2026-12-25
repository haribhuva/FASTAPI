"""Another library that we ask for books. Some days it is not well."""

import heapq
import time
from collections.abc import Iterable


class BusyError(Exception):
    """The other library says: not now (503)."""


class NoSuchBookError(Exception):
    """The other library says: we do not know this book (404)."""


class OtherLibrary:
    """It fails as often as you want, and then it is well again."""

    def __init__(self, failures: int = 0, seconds: float = 0) -> None:
        self.failures = failures
        self.seconds = seconds
        self.asked = 0

    def find(self, title: str) -> str:
        self.asked += 1
        time.sleep(self.seconds)
        if self.asked <= self.failures:
            raise BusyError
        if title == "Atlantis":
            raise NoSuchBookError
        return f"{title}: shelf 3"


def busiest_moment(moments: Iterable[float], width: float = 0.1) -> int:
    """How many requests come within the busiest tenth of a second?"""
    counts: dict[int, int] = {}
    for moment in moments:
        place = int(moment / width)
        counts[place] = counts.get(place, 0) + 1
    return max(counts.values())


class WeakServer:
    """It can answer 100 requests each second. Whoever comes too much is refused.

    It uses no real time. It gets a list of arrivals, and plays the day.
    """

    def __init__(self, each_tick: int = 10, down_until: float = 1.0) -> None:
        self.each_tick = each_tick  # a tick is a tenth of a second
        self.down_until = down_until

    def play(self, visitors: int, waits: list[list[float]]) -> tuple[int, int, int]:
        """Return the requests, the served visitors, and the busiest tick.

        waits[visitor][n] is how long this visitor waits before try n + 2.
        """
        line = [(0.0, visitor, 0) for visitor in range(visitors)]
        heapq.heapify(line)
        ticks: dict[int, int] = {}
        moments, served = [], 0
        while line:
            now, visitor, tries = heapq.heappop(line)
            moments.append(now)
            tick = int(now * 10)
            free = ticks.get(tick, 0) < self.each_tick
            if now >= self.down_until and free:
                ticks[tick] = ticks.get(tick, 0) + 1
                served += 1
            elif tries < len(waits[visitor]):
                again = now + waits[visitor][tries]
                heapq.heappush(line, (again, visitor, tries + 1))
        return len(moments), served, busiest_moment(moments)
