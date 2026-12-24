"""Compare two ways to add up the pages of 1,000,000 books stored in a file."""

import statistics
import tempfile
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path

NUMBER_OF_BOOKS = 1_000_000


def total_with_a_list(path: Path) -> int:
    with path.open() as file:
        lines = file.readlines()
    return sum(int(line) for line in lines)


def total_one_at_a_time(path: Path) -> int:
    with path.open() as file:
        return sum(int(line) for line in file)


def measure(work: Callable[[Path], int], path: Path) -> tuple[int, float, float]:
    # Time and memory are measured separately, because watching memory is slow.
    times = []
    for _ in range(7):
        start = time.perf_counter()
        total = work(path)
        times.append(time.perf_counter() - start)
    tracemalloc.start()
    work(path)
    highest = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return total, statistics.median(times), highest / 1_000_000


with tempfile.TemporaryDirectory() as folder:
    pages = Path(folder) / "pages.txt"
    pages.write_text("".join(f"{100 + n % 900}\n" for n in range(NUMBER_OF_BOOKS)))

    print(f"Books: {NUMBER_OF_BOOKS:,}")
    for name, work in [
        ("Read everything first", total_with_a_list),
        ("One line at a time", total_one_at_a_time),
    ]:
        total, seconds, megabytes = measure(work, pages)
        print(f"{name:22} total={total:,} {seconds:.3f} s {megabytes:8.2f} MB")
