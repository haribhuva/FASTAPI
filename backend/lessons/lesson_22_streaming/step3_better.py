"""Step 3: a stream in larger pieces, and a desk that survives a leaving visitor."""

import asyncio
from collections.abc import Iterator
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse, StreamingResponse

app = FastAPI(title="A desk for all")

LINES_IN_ONE_PIECE = 1_000
LONGEST_MESSAGE = 500
SECONDS_TO_SEND = 5


class Desk:
    """Everybody who is connected right now."""

    def __init__(self) -> None:
        self.visitors: set[WebSocket] = set()

    async def send_to(self, visitor: WebSocket, text: str) -> None:
        """Send to one visitor. Forget them if they are gone or too slow."""
        try:
            async with asyncio.timeout(SECONDS_TO_SEND):
                await visitor.send_text(text)
        except TimeoutError, WebSocketDisconnect, RuntimeError:
            self.visitors.discard(visitor)

    async def tell_all(self, text: str) -> None:
        async with asyncio.TaskGroup() as group:
            for visitor in list(self.visitors):
                group.create_task(self.send_to(visitor, text))


desk = Desk()


@app.get("/")
def show_page() -> FileResponse:
    return FileResponse(Path(__file__).parent / "page.html")


def catalogue_pieces() -> Iterator[str]:
    """Collect some lines, send them together, and start again."""
    lines = ["id,title\n"]
    for number in range(1, 200_001):
        lines.append(f"{number},Book {number}\n")
        if len(lines) == LINES_IN_ONE_PIECE:
            yield "".join(lines)
            lines = []
    yield "".join(lines)


@app.get("/catalogue.csv")
def download_catalogue() -> StreamingResponse:
    return StreamingResponse(catalogue_pieces(), media_type="text/csv")


@app.websocket("/desk")
async def talk(websocket: WebSocket) -> None:
    await websocket.accept()
    desk.visitors.add(websocket)
    try:
        async for text in websocket.iter_text():
            if len(text) > LONGEST_MESSAGE:
                await desk.send_to(websocket, "Please write a shorter message")
            else:
                await desk.tell_all(text)
    finally:
        desk.visitors.discard(websocket)
