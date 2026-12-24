"""Step 3: a limit for the slow service, processes for work, a lock for sharing."""

import asyncio
import threading
import time
from collections.abc import Iterator
from concurrent.futures import ProcessPoolExecutor
from typing import Annotated

import anyio.to_thread
from anyio import CapacityLimiter
from fastapi import Depends, FastAPI

app = FastAPI(title="Enough hands")

COPIES = {"left": 1}
copies_lock = threading.Lock()

# At most 10 visitors ask the old service at once. The others wait politely.
old_service_limit = CapacityLimiter(10)


def ask_old_service() -> str:
    time.sleep(1)
    return "At last"


@app.get("/slow")
async def slow() -> dict[str, str]:
    answer = await anyio.to_thread.run_sync(ask_old_service, limiter=old_service_limit)
    return {"message": answer}


@app.get("/quick")
def quick() -> dict[str, str]:
    return {"message": "Here you are"}


def add_up(limit: int) -> int:
    total = 0
    for number in range(limit):
        total += number
    return total


def open_workers() -> Iterator[ProcessPoolExecutor]:
    """Start two extra Python programs with the app, and stop them with it."""
    with ProcessPoolExecutor(max_workers=2) as workers:
        # They start at their first job, so we give each a tiny one now.
        list(workers.map(add_up, [1, 1]))
        yield workers


Workers = Annotated[ProcessPoolExecutor, Depends(open_workers, scope="lifespan")]


@app.get("/count")
async def count(workers: Workers) -> dict[str, int]:
    future = workers.submit(add_up, 5_000_000)
    return {"total": await asyncio.wrap_future(future)}


@app.post("/borrow")
def borrow() -> dict[str, str]:
    with copies_lock:
        if COPIES["left"] == 0:
            return {"message": "Sorry, no copy is left"}
        time.sleep(0.01)
        COPIES["left"] -= 1
        return {"message": "Enjoy your book"}
