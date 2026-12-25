# Lesson 88: Solutions

## Easy

1. Stream.
2. No. The page can only use it when it is complete.
3. No. Nobody is watching.
4. No. Check it first. Better still: do not let a model answer this at all.

## Medium

`my_reader.py`:

```python
import json


def read(text: str) -> tuple[str, str]:
    pieces: list[str] = []
    for block in text.split("\n\n"):
        lines = dict(line.split(": ", 1) for line in block.splitlines() if line)
        name = lines.get("event")
        if name == "piece":
            pieces.append(json.loads(lines["data"]))
        elif name in ("end", "problem"):
            return "".join(pieces), name
    return "".join(pieces), "broken"
```

## Hard

`my_pulse.py`:

```python
from collections.abc import Iterator
from queue import Empty, Queue
from threading import Thread


def with_pulse(pieces: Iterator[str], seconds: float) -> Iterator[str | None]:
    box: Queue[tuple[str, object]] = Queue()

    def carry() -> None:
        try:
            for piece in pieces:
                box.put(("piece", piece))
            box.put(("end", None))
        except Exception as error:
            box.put(("error", error))

    Thread(target=carry, daemon=True).start()
    while True:
        try:
            kind, thing = box.get(timeout=seconds)
        except Empty:
            yield None
            continue
        if kind == "end":
            return
        if kind == "error":
            raise thing
        yield thing
```

`test_my_stream.py`:

```python
import time
from collections.abc import Iterator

import pytest

from lessons.lesson_88_streaming_ai.my_pulse import with_pulse
from lessons.lesson_88_streaming_ai.my_reader import read


def test_the_reader_knows_how_it_ended() -> None:
    start = 'event: piece\ndata: "Hel"\n\nevent: piece\ndata: "lo"\n\n'
    assert read(start + 'event: end\ndata: {"stopped": "finished"}\n\n') == (
        "Hello",
        "end",
    )
    assert read(start) == ("Hello", "broken")


def test_silence_is_filled() -> None:
    def slow() -> Iterator[str]:
        yield "a"
        time.sleep(0.25)
        yield "b"
        raise ConnectionError

    seen = []
    with pytest.raises(ConnectionError):
        for piece in with_pulse(slow(), 0.1):
            seen.append(piece)
    assert [piece for piece in seen if piece] == ["a", "b"]
    assert None in seen
```

If you send a sign of life before the first piece, the 200 has left. Then you cannot answer 503 or 429 any more. It is a choice: an honest status, or an open line.

(Our helper goes on if the visitor leaves. For a real app, it must be stopped, too.)

## Quiz

1. No. The last word comes at the same time. The first one comes much earlier.
2. An error is then still a status such as 503. In the route, the 200 would be gone.
3. A broken answer looks like a finished one.
4. The tokens that nobody would read.
5. We can check the sources only at the end.
