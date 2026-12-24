"""Compare one request with no limit against one request with a limit."""

import statistics
import sys
import time
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

# Lets this file find the lesson's code when it is run directly.
sys.path.insert(0, str(Path(__file__).parents[2]))

from lessons.lesson_09_inputs import step2_breaks, step3_better  # noqa: E402


def measure(name: str, app: FastAPI, address: str) -> None:
    # `with` starts the app once. Otherwise each request pays for a new start.
    with TestClient(app) as client:
        ask(name, client, address)


def ask(name: str, client: TestClient, address: str) -> None:
    client.get(address)  # The first request also does one-time work, so skip it.
    times = []
    for _ in range(101):
        start = time.perf_counter()
        response = client.get(address)
        times.append((time.perf_counter() - start) * 1000)
    size = len(response.content)
    print(f"{name:22} {size:>10,} bytes {statistics.median(times):8.2f} ms")


measure("Smallest request", step3_better.app, "/books/1")
measure("No limit", step2_breaks.app, "/books?limit=1000000")
measure("The most we allow, 100", step3_better.app, "/books?limit=100")
