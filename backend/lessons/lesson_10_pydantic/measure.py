"""How much time does checking take? We check 20,000 books in three ways."""

import json
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path

from pydantic import TypeAdapter

# Lets this file find the lesson's code when it is run directly.
sys.path.insert(0, str(Path(__file__).parents[2]))

from lessons.lesson_10_pydantic.step3_better import NewBook  # noqa: E402

NUMBER_OF_BOOKS = 20_000
one_book = {
    "title": "Dune",
    "author": "Frank Herbert",
    "pages": 412,
    "isbn": "978-0-441-17271-9",
}
text = json.dumps([one_book] * NUMBER_OF_BOOKS)
many_books = TypeAdapter(list[NewBook])


def only_read() -> object:
    return json.loads(text)


def read_then_check() -> object:
    return [NewBook(**book) for book in json.loads(text)]


def read_and_check_together() -> object:
    return many_books.validate_json(text)


def middle_time(work: Callable[[], object]) -> float:
    times = []
    for _ in range(9):
        start = time.perf_counter()
        work()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


print(f"Books: {NUMBER_OF_BOOKS:,}")
for name, work in [
    ("Read, with no checks", only_read),
    ("Read, then check each book", read_then_check),
    ("Read and check together", read_and_check_together),
]:
    total = middle_time(work)
    each = total / NUMBER_OF_BOOKS * 1000
    print(f"{name:28} {total:8.1f} ms {each:7.2f} microseconds per book")
