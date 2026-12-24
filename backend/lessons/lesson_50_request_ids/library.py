"""One small app, and a way to measure it without a network."""

import asyncio
import time

from fastapi import FastAPI


def make_app() -> FastAPI:
    app = FastAPI()

    @app.get("/books")
    async def list_books() -> list[str]:
        return ["Dune"]

    @app.get("/broken")
    async def broken() -> None:
        raise RuntimeError("the shelf fell down")

    return app


async def ask(app, path: str = "/books") -> None:  # noqa: ANN001
    """Call the app as Uvicorn would, but throw the answer away."""
    scope = {
        "type": "http",
        "method": "GET",
        "path": path,
        "query_string": b"",
        "headers": [],
    }

    async def receive() -> dict:
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        pass

    await app(scope, receive, send)


def microseconds(app, times: int = 3_000) -> float:  # noqa: ANN001
    """Return the middle time of one request, in millionths of a second."""

    async def many() -> list[float]:
        needed = []
        for _ in range(times):
            start = time.perf_counter()
            await ask(app)
            needed.append(time.perf_counter() - start)
        return sorted(needed)

    return asyncio.run(many())[times // 2] * 1_000_000
