"""A first test: one visitor after another, in a tiny library."""

import http.client
import time

from lessons.lesson_100_load_test.library import (
    PORT,
    SMALL,
    practice_library,
    running_app,
)

VISITS = 1_000


def one_after_another(visits: int) -> tuple[float, float]:
    """Return the visits in each second, and the longest wait in milliseconds."""
    line = http.client.HTTPConnection("127.0.0.1", PORT)
    longest, start = 0.0, time.perf_counter()
    for _ in range(visits):
        before = time.perf_counter()
        line.request("GET", "/books/1")
        line.getresponse().read()
        longest = max(longest, time.perf_counter() - before)
    speed = visits / (time.perf_counter() - start)
    line.close()
    return speed, longest * 1000


def main() -> None:
    with practice_library(SMALL) as engine, running_app(engine):
        one_after_another(50)  # the first visits are always slow
        speed, longest = one_after_another(VISITS)
    print(f"{speed:.0f} visits in each second, and the longest took {longest:.0f} ms")


if __name__ == "__main__":
    main()
