"""More and more visitors at the same time: what happens to speed and waiting?

Run: uv run python -m lessons.lesson_70_latency.measure
"""

import http.client
import subprocess
import sys
import threading
import time
from pathlib import Path
from statistics import mean

from fastapi import FastAPI

from lessons.lesson_70_latency.step1_works import percentile

BACKEND = Path(__file__).parents[2]
PORT = 8770
SECONDS = 3
counter = threading.Semaphore(4)
app = FastAPI()


@app.get("/")
def answer() -> str:
    """Only four visitors are served at once, and each needs 20 ms."""
    with counter:
        time.sleep(0.020)
    return "here you are"


def visit(until: float, times: list[float]) -> None:
    """One visitor, who asks again as soon as the answer is there."""
    connection = http.client.HTTPConnection("127.0.0.1", PORT, timeout=30)
    while time.perf_counter() < until:
        start = time.perf_counter()
        connection.request("GET", "/")
        assert connection.getresponse().read()
        times.append((time.perf_counter() - start) * 1000)
    connection.close()


def wait_until_ready() -> None:
    for _ in range(100):
        try:
            visit(time.perf_counter() + 0.01, [])
            return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("the server did not start")


if __name__ == "__main__":
    command = [sys.executable, "-m", "uvicorn", "lessons.lesson_70_latency.measure:app"]
    server = subprocess.Popen(
        [*command, "--port", str(PORT), "--log-level", "error"], cwd=BACKEND
    )
    try:
        wait_until_ready()
        print("visitors  each second   p50 ms   p99 ms   speed x average")
        for visitors in (1, 2, 4, 8, 16, 32):
            times: list[float] = []
            start = time.perf_counter()
            until = start + SECONDS
            crowd = [
                threading.Thread(target=visit, args=(until, times))
                for _ in range(visitors)
            ]
            for one in crowd:
                one.start()
            for one in crowd:
                one.join()
            # The last answers come a little after the end, so we look at the clock.
            speed = len(times) / (time.perf_counter() - start)
            p50, p99 = percentile(times, 50), percentile(times, 99)
            inside = speed * mean(times) / 1000
            print(f"{visitors:8} {speed:12.0f} {p50:8.1f} {p99:8.1f} {inside:13.1f}")
    finally:
        server.terminate()
        server.wait()
