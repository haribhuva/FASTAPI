"""A page with a report, and a small load tester."""

import threading
import time
from collections.abc import Callable
from dataclasses import dataclass

from lessons.lesson_70_latency.step1_works import percentile

# (title, member): 6,000 loans of 1,500 different books
LOANS = [(f"Book {n * 7 % 1_500}", n % 300) for n in range(6_000)]


@dataclass
class Result:
    each_second: float
    p50: float
    p99: float

    def __str__(self) -> str:
        return (
            f"{self.each_second:7.0f} each second"
            f"   p50 {self.p50:6.1f} ms   p99 {self.p99:6.1f} ms"
        )


def load_test(
    visit: Callable[[], object], visitors: int = 4, seconds: float = 2
) -> Result:
    """Let some visitors ask again and again, and describe how long they waited."""
    times: list[float] = []
    until = time.perf_counter() + seconds

    def keep_asking() -> None:
        while time.perf_counter() < until:
            start = time.perf_counter()
            visit()
            times.append((time.perf_counter() - start) * 1000)

    crowd = [threading.Thread(target=keep_asking) for _ in range(visitors)]
    for one in crowd:
        one.start()
    for one in crowd:
        one.join()
    return Result(len(times) / seconds, percentile(times, 50), percentile(times, 99))
