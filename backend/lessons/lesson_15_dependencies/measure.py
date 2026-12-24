"""Measure what dependencies cost, without any network.

You only need to run this file. You do not need to understand each line.
"""

import asyncio
import statistics
import time
from collections.abc import Callable

from fastapi import Depends, FastAPI

REPEATS = 300
SCOPE = {
    "type": "http",
    "asgi": {"version": "3.0"},
    "http_version": "1.1",
    "method": "GET",
    "scheme": "http",
    "path": "/",
    "raw_path": b"/",
    "root_path": "",
    "query_string": b"",
    "headers": [],
    "client": ("127.0.0.1", 50000),
    "server": ("127.0.0.1", 8000),
}


def make_def() -> Callable:
    def small_job() -> int:
        return 1

    return small_job


def make_async() -> Callable:
    async def small_job() -> int:
        return 1

    return small_job


def make_app(make_job: Callable, count: int) -> FastAPI:
    app = FastAPI()

    @app.get("/", dependencies=[Depends(make_job()) for _ in range(count)])
    async def show() -> int:
        return 1

    return app


async def ask(app: FastAPI) -> int:
    """Do what Uvicorn does: call the app with one request."""
    status = 0

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        nonlocal status
        status = message.get("status", status)

    await app(dict(SCOPE), receive, send)
    return status


async def main() -> None:
    apps = {
        "no dependency": make_app(make_def, 0),
        "3 with async def": make_app(make_async, 3),
        "3 with def": make_app(make_def, 3),
    }
    times = {name: [] for name in apps}
    for app in apps.values():
        assert await ask(app) == 200
    for _ in range(9):
        for name, app in apps.items():
            start = time.perf_counter()
            for _ in range(REPEATS):
                await ask(app)
            times[name].append((time.perf_counter() - start) / REPEATS * 1_000)
    for name, rounds in times.items():
        print(f"{name:<18}{statistics.median(rounds):6.2f} ms")


if __name__ == "__main__":
    asyncio.run(main())
