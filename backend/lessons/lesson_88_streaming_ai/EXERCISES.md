# Lesson 88: Exercises

## Easy: stream or not?

1. A long answer in a chat.
2. A card for a book, as JSON.
3. A summary that a worker writes at night.
4. "Is this mushroom poisonous?"

## Medium: read the stream

In `my_reader.py`, write `read(text: str) -> tuple[str, str]`. It gets the whole text of a stream from step 3. It returns all pieces joined, and how it ended: `"end"`, `"problem"` or `"broken"` if neither came. The text looks like this, with an empty line after each event:

```text
event: piece
data: "Hello "

event: end
data: {"stopped": "finished"}
```

What stands after `data: ` is JSON, so read it with `json.loads`.

## Hard: a sign of life

A model may think for 20 seconds before the first word. Some proxies close a silent line. In `my_pulse.py`, write

`with_pulse(pieces: Iterator[str], seconds: float) -> Iterator[str | None]`

It passes the pieces on. If no piece comes for `seconds`, it gives `None`, again and again. (The route would turn it into `ServerSentEvent(comment="still here")`.) Use a helper thread and a `queue.Queue`.

Why would you send this only **after** the first piece? And which advantage do you lose if you send it before?

## Quiz

1. Is a stream faster?
2. Why do we wait for the first piece in a dependency?
3. What is wrong with `except AiNotReadyError: return`?
4. What does `pieces.close()` save?
5. Why are the pieces of our app only a draft?
