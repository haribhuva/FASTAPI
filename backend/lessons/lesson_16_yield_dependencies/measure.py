"""How long is one key away when the answer is sent slowly?

You only need to run this file. You do not need to understand each line.
"""

import asyncio
import time
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.responses import StreamingResponse

app = FastAPI()
seconds_away = []


async def get_key() -> AsyncIterator[str]:
    start = time.perf_counter()
    try:
        yield "key A"
    finally:
        seconds_away.append(time.perf_counter() - start)


async def slow_pages() -> AsyncIterator[bytes]:
    """Send ten pages, as a slow phone would receive them."""
    for _ in range(10):
        await asyncio.sleep(0.1)
        yield b"one page"


@app.get("/normal")
async def normal(key: Annotated[str, Depends(get_key)]) -> StreamingResponse:
    return StreamingResponse(slow_pages())


@app.get("/early")
async def early(
    key: Annotated[str, Depends(get_key, scope="function")],
) -> StreamingResponse:
    return StreamingResponse(slow_pages())


async def ask(path: str) -> None:
    """Do what Uvicorn does: call the app with one request."""
    asked = False

    async def receive() -> dict:
        nonlocal asked
        if asked:
            await asyncio.sleep(60)
        asked = True
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message: dict) -> None:
        pass

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "GET",
        "scheme": "http",
        "path": path,
        "raw_path": path.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": [],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
    }
    await app(scope, receive, send)


async def main() -> None:
    for path, name in (("/normal", "Normal"), ("/early", 'scope="function"')):
        await ask(path)
        print(f"{name:<18} key away for {seconds_away[-1] * 1_000:8.1f} ms")


if __name__ == "__main__":
    asyncio.run(main())
