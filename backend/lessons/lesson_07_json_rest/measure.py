"""Compare sending 100,000 books with sending only the one that was asked for."""

import json
import statistics
import time
from collections.abc import Callable

NUMBER_OF_BOOKS = 100_000
books = [
    {"id": n, "title": f"Book {n}", "author": f"Author {n % 5000}", "copies": n % 7}
    for n in range(NUMBER_OF_BOOKS)
]


def whole_list() -> str:
    return json.dumps(books)


def one_book() -> str:
    return json.dumps(books[-1])


def measure(name: str, answer: Callable[[], str], repeats: int) -> None:
    times = []
    for _ in range(7):
        start = time.perf_counter()
        for _ in range(repeats):
            # Both sides matter: the server writes the text, and the client reads it.
            json.loads(answer())
        times.append((time.perf_counter() - start) / repeats * 1000)
    size = len(answer().encode())
    print(f"{name:18} {size:>10,} bytes {statistics.median(times):10.3f} ms")


print(f"Books: {NUMBER_OF_BOOKS:,}")
measure("GET /books", whole_list, repeats=1)
measure("GET /books/99999", one_book, repeats=10_000)
