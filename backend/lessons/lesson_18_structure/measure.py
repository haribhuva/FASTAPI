"""Compare opening the catalogue for each request with opening it once.

You only need to run this file. You do not need to understand each line.
"""

import contextlib
import io
import statistics
import sys
import time
from pathlib import Path

from fastapi.testclient import TestClient

# Lets this file find the lesson's code when it is run directly.
sys.path.insert(0, str(Path(__file__).parents[2]))

from lessons.lesson_18_structure import step2_breaks, step3_better  # noqa: E402


def middle_time(client: TestClient, path: str, rounds: int) -> float:
    times = []
    for _ in range(rounds):
        start = time.perf_counter()
        assert client.get(path).json() == {"title": "Dune"}
        times.append((time.perf_counter() - start) * 1_000)
    return statistics.median(times)


if __name__ == "__main__":
    # The programs print their own lines, which we do not need here.
    with contextlib.redirect_stdout(io.StringIO()):
        every_time = middle_time(TestClient(step2_breaks.app), "/slow/1", 5)
        with TestClient(step3_better.app) as client:
            once = middle_time(client, "/books/1", 200)
    print(f"Open it for each request: {every_time:8.1f} ms")
    print(f"Open it once:             {once:8.1f} ms")
