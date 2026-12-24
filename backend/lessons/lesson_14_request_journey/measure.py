"""Measure what each layer adds to one small request, without any network.

You only need to run this file. You do not need to understand each line.
"""

import asyncio
import statistics
import time

from fastapi import FastAPI
from pydantic import BaseModel
from starlette.applications import Starlette
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Route

REPEATS = 1_000
START = {
    "type": "http.response.start",
    "status": 200,
    "headers": [(b"content-type", b"application/json")],
}


class Book(BaseModel):
    id: int
    title: str


async def by_hand(scope, receive, send) -> None:  # noqa: ANN001
    await send(START)
    await send({"type": "http.response.body", "body": b'{"id":1,"title":"Dune"}'})


async def show_book(request: Request) -> JSONResponse:
    return JSONResponse({"id": int(request.path_params["book_id"]), "title": "Dune"})


with_starlette = Starlette(routes=[Route("/books/{book_id}", show_book)])

with_async_def = FastAPI()
with_def = FastAPI()


@with_async_def.get("/books/{book_id}")
async def show_async(book_id: int) -> Book:
    return Book(id=book_id, title="Dune")


@with_def.get("/books/{book_id}")
def show(book_id: int) -> Book:
    return Book(id=book_id, title="Dune")


async def ask(app) -> bytes:  # noqa: ANN001
    """Do what Uvicorn does: call the app with one request."""
    body = b""

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        nonlocal body
        body += message.get("body", b"")

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": "/books/1",
        "raw_path": b"/books/1",
        "root_path": "",
        "query_string": b"",
        "headers": [(b"host", b"localhost")],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
        "state": {},
    }
    await app(scope, receive, send)
    return body


async def main() -> None:
    apps = {
        "ASGI by hand": by_hand,
        "Starlette": with_starlette,
        "FastAPI, async def": with_async_def,
        "FastAPI, def": with_def,
    }
    times = {name: [] for name in apps}
    for app in apps.values():
        assert await ask(app) == b'{"id":1,"title":"Dune"}'
    for _ in range(9):
        for name, app in apps.items():
            start = time.perf_counter()
            for _ in range(REPEATS):
                await ask(app)
            times[name].append((time.perf_counter() - start) / REPEATS * 1_000_000)
    trips = []
    for _ in range(9):
        start = time.perf_counter()
        for _ in range(REPEATS):
            await run_in_threadpool(int)
        trips.append((time.perf_counter() - start) / REPEATS * 1_000_000)
    times["One thread trip"] = trips
    for name, rounds in times.items():
        print(f"{name:<20}{statistics.median(rounds):8.1f} microseconds")


if __name__ == "__main__":
    asyncio.run(main())
