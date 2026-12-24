"""What does compression save, and what does it cost?

Run: uv run python -m lessons.lesson_51_browser_rules.measure
"""

import gzip
import time

from fastapi.testclient import TestClient

from lessons.lesson_51_browser_rules.library import make_app

if __name__ == "__main__":
    body = TestClient(make_app()).get("/books").content
    print(f"100 books: {len(body):6} bytes")
    for level in (1, 5, 9):
        times = []
        for _ in range(500):
            start = time.perf_counter()
            small = gzip.compress(body, compresslevel=level)
            times.append(time.perf_counter() - start)
        print(
            f"level {level}: {len(small):6} bytes, {sorted(times)[250] * 1e6:4.0f} µs"
        )
    short = b'{"id": 1, "title": "Dune"}'
    print(f"one short answer: {len(short)} bytes, packed {len(gzip.compress(short))}")
