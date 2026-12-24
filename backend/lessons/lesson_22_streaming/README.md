# Lesson 22: Streaming and WebSockets

After this lesson you can send large data in pieces, send news to a visitor as it happens, and hold a conversation in both directions.

## 1. The problem

So far, every request gets one complete answer, and then it is over. Three wishes do not fit:

- A visitor downloads the whole catalogue. It has two million lines. Must we build all of it before the first byte leaves?
- A visitor stands in a queue, and wants to see their place change. Must their browser ask again every second?
- A visitor and a librarian want to write to each other. Who asks, and who answers?

## 2. First principles

An HTTP answer does not have to be sent in one go. The server may send the headers, then some bytes, then more bytes. Sending an answer piece by piece is called
**streaming**.

There are three tools, and the question is always: **who needs to speak, and how often?**

| Tool | Who speaks | Good for |
|---|---|---|
| A **streamed answer** | The server, until the file is complete | Large downloads |
| **Server-sent events** (SSE) | The server, whenever it has news | Progress, news, and later the words of an AI answer |
| A **WebSocket** | Both, at any time | Chat, games, working together |

```mermaid
sequenceDiagram
    participant V as Visitor
    participant S as Server
    V->>S: SSE: one question
    S->>V: news
    S->>V: news
    V->>S: WebSocket: open
    S->>V: a message
    V->>S: a message
    S->>V: a message
```

SSE is normal HTTP. A WebSocket begins as an HTTP request, and then both sides change to another set of rules.

**In the library:** a streamed answer is a trolley that brings books load by load. SSE is the loudspeaker. A WebSocket is a telephone.

**Where this picture stops being accurate:** nobody forgets a ringing telephone. A program easily forgets a connection that is still open, and each one costs some memory.

## 3. Make it work

[step1_works.py](step1_works.py) has all three, and a small page to try them.

**A streamed answer** uses a generator from lesson 5:

```python
def catalogue_lines() -> Iterator[str]:
    """Make the lines one by one, and never hold them all."""
    yield "id,title\n"
    for number in range(1, 1_001):
        yield f"{number},Book {number}\n"


@app.get("/catalogue.csv")
def download_catalogue() -> StreamingResponse:
    return StreamingResponse(catalogue_lines(), media_type="text/csv")
```

`StreamingResponse` comes from `fastapi.responses`. It takes the next piece, sends it, and takes the next one. `media_type` becomes the `Content-Type` header. CSV is a simple format for tables: one line for each row, with commas
between the values.

**Server-sent events** use `yield` in the route itself:

```python
@app.get("/queue", response_class=EventSourceResponse)
async def watch_queue() -> AsyncIterator[int]:
    """Tell the visitor how many people are before them."""
    for people in (3, 2, 1, 0):
        yield people
        await asyncio.sleep(1)
```

`EventSourceResponse` comes from `fastapi.sse`. `AsyncIterator[int]` is the type hint for an `async def` function that yields whole numbers.

**A WebSocket** has its own decorator:

```python
@app.websocket("/desk")
async def talk(websocket: WebSocket) -> None:
    """Answer every message until the visitor leaves."""
    await websocket.accept()
    async for text in websocket.iter_text():
        await websocket.send_text(f"The librarian read: {text}")
```

`accept()` picks up the telephone. `async for` is a `for` loop that may wait for the next item. It ends when the visitor leaves. Uvicorn needs the package `websockets` for this. It is in our
project since this lesson.

The files also use `FileResponse`, which sends a file, and `PlainTextResponse`, which sends plain text. `Path(__file__).parent` is the folder of the Python file itself.

```bash
uv run uvicorn lessons.lesson_22_streaming.step1_works:app
```

1. Open http://127.0.0.1:8000. Press **Ask**. The number of people changes every second, and your browser asked only once.
2. Write something in the second field, and press **Send**. The librarian answers.
3. In a second terminal, see what SSE really sends. `curl` is a program that shows an answer in the terminal, and `-N` tells it not to wait for the end. (If your computer does not know
   `curl`, open the address in the browser.)

```bash
curl -N http://127.0.0.1:8000/queue
```

```text
data: 3

data: 2

data: 1

data: 0
```

It is only text: the word `data:`, the value, and an empty line.

When such a stream ends, a browser **asks again by itself**. That is useful when a connection breaks. Our page switches it off, because our queue has an end.

4. Look at the streamed answer too: `curl http://127.0.0.1:8000/catalogue.csv`. A thousand lines run past.

The page itself is in [page.html](page.html). It contains JavaScript, the language of browsers. You do not need to understand it.

Press Ctrl+C to stop the server. Uvicorn closes WebSockets itself, but it waits for an answer that is still being sent.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has three mistakes:

```bash
uv run uvicorn lessons.lesson_22_streaming.step2_breaks:app
```

**Mistake 1: everything first.** `/catalogue.csv` builds the whole text, and then sends it. The visitor waits without seeing anything, and the text fills our memory.

**Mistake 2: an error in the middle.** Ask for the short file in a second terminal:

```bash
curl -N http://127.0.0.1:8000/short.csv
```

```text
id,title
1,Dune
curl: (18) transfer closed with outstanding read data remaining
```

You get two lines, and then the connection breaks. (A browser may only show a failed download.)

The terminal shows `RuntimeError: the database has gone away`, but Uvicorn also wrote `200 OK`. **The status leaves before the first piece.** When the error came, it was too late to say 500.

**Mistake 3: people who left.** This desk sends each message to everybody:

```python
VISITORS.append(websocket)
async for text in websocket.iter_text():
    for visitor in VISITORS:
        await visitor.send_text(text)
```

Open http://127.0.0.1:8000 in **two** tabs. (The **Ask** button works only in step 1.) Send a message in one, and both show it. Now close the first tab, and send a message in the second. Nothing appears.

The first visitor is still in the list. Sending to them raises an error, which ends the connection of the **second** visitor. Somebody who left has thrown out somebody who stayed. New tabs fail
in the same way, until you restart the server. The last line of the long error in the terminal is `WebSocketDisconnect`.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) repairs the catalogue and the desk.

### Send larger pieces

```python
def catalogue_pieces() -> Iterator[str]:
    """Collect some lines, send them together, and start again."""
    lines = ["id,title\n"]
    for number in range(1, 200_001):
        lines.append(f"{number},Book {number}\n")
        if len(lines) == LINES_IN_ONE_PIECE:
            yield "".join(lines)
            lines = []
    yield "".join(lines)
```

`"".join(lines)` joins a list of texts into one. The last `yield` sends the lines that are left. Section 6 shows why this matters so much.

### Check before the first piece

There is no way to change a status that has already left. So do everything that can fail **before** you return the `StreamingResponse`: check the visitor, find the data, connect to the database. For the
rest, the broken connection tells the visitor that the file is not complete.

### Forget people who are gone or too slow

```python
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
```

- `set()` makes an empty set, which holds each visitor once. `add` puts one in. `discard` takes one out, and does not complain if they are not there.
- `except` with several names catches several kinds of errors. In lesson 3 they stood in brackets. Since Python 3.14 you may leave the brackets out.
- Every visitor gets a task of their own, with a time limit, as in lesson 13. The others get the
  message at once. Only the visitor who wrote it may wait up to 5 seconds before their next message is read.
- `list(self.visitors)` makes a copy. While we send, somebody may leave, and lesson 20 showed what happens if a collection changes during a loop.

The route uses `finally`, so a visitor is always forgotten:

```python
desk.visitors.add(websocket)
try:
    async for text in websocket.iter_text():
        ...
finally:
    desk.visitors.discard(websocket)
```

The full route also refuses messages longer than 500 characters, because a visitor can send anything.

```bash
uv run uvicorn lessons.lesson_22_streaming.step3_better:app
```

Try the two tabs again. When one closes, the other continues to work. Press Ctrl+C to stop the server.

**Why it works:** each visitor is a separate risk. An error, a slow line or a goodbye now touches only one of them.

**What is still missing:** a visitor who is too slow is only taken off the list. They hear nothing more, and nobody tells them. And the desk does not know who is writing. Part D brings that. Until then, never open such a desk to strangers.

## 6. Make it fast

```bash
uv run python lessons/lesson_22_streaming/measure.py
```

It takes about half a minute, and the memory part works on Linux only. On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| What we send | First byte after | Last byte after | More memory in the server |
|---|---|---|---|
| 20,000 lines, one by one | 5.6 ms | **15,491.6 ms** | 0.0 MB |
| 20,000 lines, 1,000 together | 7.0 ms | 47.1 ms | 0.1 MB |
| 2,000,000 lines, all at once | 2,734.0 ms | 2,763.8 ms | 77.8 MB |
| 2,000,000 lines, 1,000 together | 6.8 ms | 4,051.6 ms | 0.1 MB |

**The first two rows** send the same file. One by one, it takes more than 300 times as long. Our generator is a normal `def`, so FastAPI fetches every piece with a trip to a helper thread, as in
lesson 14. And every piece is sent on its own. Few large pieces need few trips.

**The last two rows** show what streaming is for. The first byte comes at once, and the memory stays flat. But the **whole** file takes longer: 4.1 seconds instead of 2.8. Streaming is not faster. It is earlier,
and lighter.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| One complete answer | Memory, and a wait before the first byte | For large data |
| Streaming | An error in the middle cannot change the status | For small answers. It only makes them more complicated |
| SSE | The visitor cannot answer on the same line | When both sides must speak |
| WebSocket | An open connection for each visitor, and you must handle everyone who leaves | When only the server speaks. SSE is simpler |
| Asking again every few seconds | Many empty answers | It is fine if news is rare and may come a little late |

Our `Desk` lives in the memory of one process. If you run the app twice, the two desks do not know each other. Then they need a shared place between them.
Lessons 72 and 82 bring the pieces for that.

## What changed in the Smart Library

Only the package `websockets` was added. In Part F, "Ask the Librarian" will send its answers word by word, and it will use SSE.

## Remember

- Ask first: who needs to speak?
- Streaming starts earlier and saves memory. It is not faster.
- Send reasonable pieces, not tiny ones.
- The status leaves before the first piece. Check everything before that.
- People leave without saying goodbye. Expect it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/advanced/stream-data.md`, `tutorial/server-sent-events.md` and `advanced/websockets.md`
- All answers and numbers came from real runs. In a second run of [measure.py](measure.py), the last bytes came after 15,591.4, 46.0, 2,646.6 and 4,026.3 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
