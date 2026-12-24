# Lesson 22: Solutions

## Easy

1. One normal answer.
2. SSE. Only the server speaks.
3. A WebSocket. Both sides speak.
4. A streamed answer.
5. SSE.

## Medium

```python
import asyncio
from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import FastAPI, Path
from fastapi.sse import EventSourceResponse

app = FastAPI(title="Closing time")


@app.get("/closing/{minutes}", response_class=EventSourceResponse)
async def count_down(
    minutes: Annotated[int, Path(ge=1, le=60)],
) -> AsyncIterator[int]:
    for left in range(minutes, -1, -1):
        yield left
        await asyncio.sleep(0.1)
```

```bash
uv run uvicorn lessons.lesson_22_streaming.my_countdown:app
```

For 61 you get a 422. The input is checked before the first piece is sent, so the status can still be chosen.

## Hard

Only the route changes in `my_desk.py`:

```python
@app.websocket("/desk")
async def talk(websocket: WebSocket) -> None:
    await websocket.accept()
    desk.visitors.add(websocket)
    try:
        await desk.tell_all(f"Somebody came in. Visitors: {len(desk.visitors)}")
        async for text in websocket.iter_text():
            if len(text) > LONGEST_MESSAGE:
                await desk.send_to(websocket, "Please write a shorter message")
            else:
                await desk.tell_all(text)
    finally:
        desk.visitors.discard(websocket)
        await desk.tell_all(f"Somebody left. Visitors: {len(desk.visitors)}")
```

`test_my_desk.py`:

```python
from fastapi.testclient import TestClient

from lessons.lesson_22_streaming.my_desk import app

client = TestClient(app)


def test_everybody_knows_who_comes_and_goes() -> None:
    with client.websocket_connect("/desk") as first:
        assert first.receive_text() == "Somebody came in. Visitors: 1"
        with client.websocket_connect("/desk"):
            assert first.receive_text() == "Somebody came in. Visitors: 2"
        assert first.receive_text() == "Somebody left. Visitors: 1"
```

```bash
uv run pytest lessons/lesson_22_streaming/test_my_desk.py
```

First take the visitor out of the set, and then tell the others. In the other order, the number would be wrong, and we would write to somebody who is gone.

## Quiz

1. The status 200 has already been sent, before the first piece.
2. With SSE only the server speaks, over normal HTTP. With a WebSocket both sides speak at any time.
3. Every piece needed its own trip to a helper thread, and was sent on its own.
4. No, often a little later. But its first byte comes much sooner, and the server needs less memory.
5. They were still in the list. Sending to them raised an error, and that error ended the connection of the visitor who was writing.
