# Lesson 22: Exercises

## Easy: which tool?

Choose: one normal answer, a streamed answer, SSE, or a WebSocket.

1. Show one book
2. Show how far a long import has come, in percent
3. Two members read and mark the same text together
4. Download a list of ten million loans
5. Tell a member that their reserved book has arrived, while the page is open

## Medium: a countdown to closing time

In `my_countdown.py` in this folder, write `GET /closing/{minutes}` with SSE. It sends the minutes that are left, down to 0, with a tenth of a second between them. (We pretend that a minute is
short.)

- `range(5, -1, -1)` gives 5, 4, 3, 2, 1, 0. The three values are: start, stop **before** this, and step.
- `minutes` must be between 1 and 60. Use `Path(ge=1, le=60)`, as in lesson 9. Import this `Path` from `fastapi`, not from `pathlib`.

Start it with `uv run uvicorn lessons.lesson_22_streaming.my_countdown:app`. Look at it with `curl -N http://127.0.0.1:8000/closing/5`. Then ask for 61. What status do you get, and why is it not too late for one?

## Hard: who is at the desk?

Copy [step3_better.py](step3_better.py) to `my_desk.py`. Change it so that:

1. a new visitor is announced to **everybody** with `Somebody came in. Visitors: 2`,
2. when somebody leaves, the others read `Somebody left. Visitors: 1`.

In `test_my_desk.py`, prove both. A test opens a WebSocket like this:

```python
with client.websocket_connect("/desk") as first:
    assert first.receive_text() == "Somebody came in. Visitors: 1"
```

Open the second visitor with another `with`, **inside** the first.

Think about the order: when must the visitor who leaves be taken out of the set?

## Quiz

1. Why can a streamed answer not become a 500 in the middle?
2. What is the difference between SSE and a WebSocket?
3. Why was the file with 20,000 small pieces so slow?
4. Is a streamed file ready sooner than one that is sent complete?
5. In step 2, why did a visitor who left disturb one who stayed?
