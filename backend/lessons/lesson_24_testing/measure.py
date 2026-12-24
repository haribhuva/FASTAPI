"""How long does one check of the same rule take, in three ways?

Run: uv run python -m lessons.lesson_24_testing.measure
"""

import subprocess
import sys
import time
from collections.abc import Callable
from datetime import date
from statistics import median

import httpx2
from fastapi.testclient import TestClient

from lessons.lesson_24_testing.library import app, late_fee

PORT = 8764
APP = "lessons.lesson_24_testing.library:app"


def call_the_function() -> None:
    assert late_fee(date(2026, 3, 10), date(2026, 3, 13)) == 15


def use_the_test_client() -> None:
    client = TestClient(app)
    client.put("/loans/7", params={"due": "2020-01-01"})
    assert client.get("/loans/7/fee").json() == {"cents": 100}


def start_a_real_server() -> None:
    command = [sys.executable, "-m", "uvicorn", APP, "--port", str(PORT)]
    command += ["--log-level", "critical"]
    server = subprocess.Popen(command)
    try:
        with httpx2.Client(base_url=f"http://127.0.0.1:{PORT}") as web:
            for _ in range(1_000):
                try:
                    web.put("/loans/7", params={"due": "2020-01-01"})
                    break
                except httpx2.ConnectError:
                    time.sleep(0.01)
            assert web.get("/loans/7/fee").json() == {"cents": 100}
    finally:
        server.terminate()
        server.wait()


def milliseconds(check: Callable[[], None], times: int) -> float:
    results = []
    for _ in range(times):
        start = time.perf_counter()
        check()
        results.append((time.perf_counter() - start) * 1_000)
    return median(results)


if __name__ == "__main__":
    print(f"call the function     {milliseconds(call_the_function, 1_000):10.4f} ms")
    print(f"TestClient            {milliseconds(use_the_test_client, 100):10.4f} ms")
    print(f"start a real server   {milliseconds(start_a_real_server, 7):10.4f} ms")
