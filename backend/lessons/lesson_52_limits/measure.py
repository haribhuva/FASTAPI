"""What does the limit cost, and what does it protect?

Run: uv run python -m lessons.lesson_52_limits.measure
"""

import asyncio
import time
import tracemalloc

from lessons.lesson_52_limits.library import make_app
from lessons.lesson_52_limits.step3_better import Buckets, safe_app


async def send_huge(app) -> int:  # noqa: ANN001
    """Send 50 MB in 500 pieces, as Uvicorn would hand them over."""
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/reviews",
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
    }
    sent = 0
    status = 0

    async def receive() -> dict:
        nonlocal sent
        sent += 1
        return {"type": "http.request", "body": bytes(100_000), "more_body": sent < 500}

    async def send(message: dict) -> None:
        nonlocal status
        status = message.get("status", status)

    await app(scope, receive, send)
    return status


def post_huge(app) -> tuple[int, float, float]:  # noqa: ANN001
    """Return the status, the seconds, and the most megabytes that Python held."""
    tracemalloc.start()
    start = time.perf_counter()
    status = asyncio.run(send_huge(app))
    needed = time.perf_counter() - start
    most = tracemalloc.get_traced_memory()[1] / 1_000_000
    tracemalloc.stop()
    return status, needed, most


if __name__ == "__main__":
    buckets = Buckets(size=5, each_second=1)
    start = time.perf_counter()
    for n in range(200_000):
        buckets.wait_for(str(n % 1_000))
    each = (time.perf_counter() - start) / 200_000 * 1e6
    print(f"one look into the bucket: {each:.1f} µs")
    for name, app in (("no limit", make_app()), ("limit", safe_app(buckets))):
        status, needed, most = post_huge(app)
        print(f"{name:8} {status} {needed * 1000:4.0f} ms {most:5.1f} MB")
