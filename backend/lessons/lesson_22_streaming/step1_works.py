"""Step 1: three ways to send more than one answer."""

import asyncio
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.sse import EventSourceResponse

app = FastAPI(title="Live library")


@app.get("/")
def show_page() -> FileResponse:
    """Show a small page to try the queue and the desk."""
    return FileResponse(Path(__file__).parent / "page.html")


def catalogue_lines() -> Iterator[str]:
    """Make the lines one by one, and never hold them all."""
    yield "id,title\n"
    for number in range(1, 1_001):
        yield f"{number},Book {number}\n"


@app.get("/catalogue.csv")
def download_catalogue() -> StreamingResponse:
    return StreamingResponse(catalogue_lines(), media_type="text/csv")


@app.get("/queue", response_class=EventSourceResponse)
async def watch_queue() -> AsyncIterator[int]:
    """Tell the visitor how many people are before them."""
    for people in (3, 2, 1, 0):
        yield people
        await asyncio.sleep(1)


@app.websocket("/desk")
async def talk(websocket: WebSocket) -> None:
    """Answer every message until the visitor leaves."""
    await websocket.accept()
    async for text in websocket.iter_text():
        await websocket.send_text(f"The librarian read: {text}")
