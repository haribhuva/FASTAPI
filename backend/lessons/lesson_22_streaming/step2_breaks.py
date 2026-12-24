"""Step 2: DO NOT USE IN PRODUCTION. Streams that eat memory, lie, and die."""

from collections.abc import Iterator
from pathlib import Path

from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse, PlainTextResponse, StreamingResponse

app = FastAPI(title="Broken streams")

VISITORS: list[WebSocket] = []


@app.get("/")
def show_page() -> FileResponse:
    return FileResponse(Path(__file__).parent / "page.html")


@app.get("/catalogue.csv")
def download_catalogue() -> PlainTextResponse:
    # The mistake: the whole file is built in memory before the first byte leaves.
    text = "id,title\n"
    for number in range(1, 200_001):
        text += f"{number},Book {number}\n"
    return PlainTextResponse(text, media_type="text/csv")


def lines_with_a_problem() -> Iterator[str]:
    yield "id,title\n"
    yield "1,Dune\n"
    raise RuntimeError("the database has gone away")


@app.get("/short.csv")
def download_short() -> StreamingResponse:
    # The mistake: status 200 has already left when the error happens.
    return StreamingResponse(lines_with_a_problem(), media_type="text/csv")


@app.websocket("/desk")
async def talk(websocket: WebSocket) -> None:
    await websocket.accept()
    VISITORS.append(websocket)
    # The mistake: a visitor who leaves stays in the list for ever.
    async for text in websocket.iter_text():
        for visitor in VISITORS:
            await visitor.send_text(text)
