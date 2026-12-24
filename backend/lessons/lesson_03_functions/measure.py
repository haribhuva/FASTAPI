"""Compare searching a list with looking in a dictionary, using 100,000 books."""

import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path

# Lets this file find the lesson's code when it is run directly.
sys.path.insert(0, str(Path(__file__).parents[2]))

from lessons.lesson_03_functions.step1_works import find_book  # noqa: E402
from lessons.lesson_03_functions.step3_better import build_catalogue  # noqa: E402

NUMBER_OF_BOOKS = 100_000


def middle_time(work: Callable[[], object], repeats: int, rounds: int = 15) -> float:
    """Return the median time of one call, in microseconds."""
    times = []
    for _ in range(rounds):
        start = time.perf_counter()
        for _ in range(repeats):
            work()
        times.append((time.perf_counter() - start) / repeats * 1_000_000)
    return statistics.median(times)


books = [{"isbn": str(n), "title": f"Book {n}"} for n in range(NUMBER_OF_BOOKS)]
last = str(NUMBER_OF_BOOKS - 1)
catalogue = build_catalogue(books)

assert find_book(books, last) == catalogue.get(last)

build = middle_time(lambda: build_catalogue(books), repeats=3)
slow = middle_time(lambda: find_book(books, last), repeats=20)
fast = middle_time(lambda: catalogue.get(last), repeats=100_000)

print(f"Books: {NUMBER_OF_BOOKS:,}. We look for the last one.")
print(f"Search the list:           {slow:12,.2f} microseconds")
print(f"Look in the dictionary:    {fast:12,.2f} microseconds")
print(f"Build the dictionary once: {build:12,.2f} microseconds")
print(f"Dictionary's extra memory: {sys.getsizeof(catalogue) / 1_048_576:.1f} MB")
