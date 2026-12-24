# Lesson 16: Dependencies with `yield`

After this lesson you can lend something to a request, and be sure that it comes back, even after an error.

## 1. The problem

The reading room has two keys. A visitor takes one, uses the room, and gives it back.

One day a visitor asks for a seat that does not exist. The clerk says "sorry", and both forget about the key. The next day it happens
again. Now both keys are gone, and nobody can enter. Every visitor hears "no key is free", although the room is empty.

Programs lend things too. The most important example comes in Part C: a **connection** to the database. There are only a few of them,
just like the keys.

## 2. First principles

Some things must be given back after use. The work has three parts: take, use, give back. In lesson 5 you met two tools for this:

- `yield` hands over a value and **pauses** the function. Later, the function continues after that line.
- `finally` runs in every case, also after an error.

FastAPI joins them. A dependency may use `yield` in place of `return`:

```mermaid
sequenceDiagram
    participant D as get_key
    participant F as Your function
    participant V as Visitor
    D->>F: yield the key
    Note over D: paused
    F->>V: the answer
    Note over D: continues after yield
    D->>D: put the key back
```

**In the library:** the clerk lends you the key, and keeps your library card until you return. The clerk does not forget, because your
card is still on the desk.

**Where this picture stops being accurate:** you could run away with the key. A request cannot. When it ends, for any reason, FastAPI
goes back to the paused function.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
FREE_KEYS = ["key A", "key B"]


def get_key() -> Iterator[str]:
    key = FREE_KEYS.pop()
    print(f"take {key}")
    yield key
    FREE_KEYS.append(key)
    print(f"give back {key}")
```

`FREE_KEYS.pop()` takes the last item **out** of the list, and gives it to you. `append` puts one in. `Iterator[str]` is the type hint for
a function that yields text, as in lesson 5.

You use it exactly like the dependencies of lesson 15:

```python
@app.get("/room")
def visit_room(key: Annotated[str, Depends(get_key)]) -> dict[str, str]:
    print(f"use {key}")
    return {"message": f"You opened the room with {key}"}
```

```bash
uv run uvicorn lessons.lesson_16_yield_dependencies.step1_works:app --reload
```

Visit http://127.0.0.1:8000/room, and look at the terminal:

```text
take key B
use key B
INFO:     127.0.0.1:40670 - "GET /room HTTP/1.1" 200 OK
give back key B
```

Look at the last two lines. The answer is sent **first**, and then the key comes back.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has the same dependency. Now the room has seats 1 to 20, and a higher number gives a 404. If no key is
free, the visitor gets a 503, which means "we cannot help you at the moment". The check is `if not FREE_KEYS:`. In a condition, an empty list counts as "no".

```bash
uv run uvicorn lessons.lesson_16_yield_dependencies.step2_breaks:app --reload
```

Visit these addresses in this order:

| Visit | Status | Answer |
|---|---|---|
| http://127.0.0.1:8000/room/5 | 200 | `Seat 5 is yours, with key B` |
| http://127.0.0.1:8000/room/99 | 404 | `There are only 20 seats` |
| http://127.0.0.1:8000/room/99 | 404 | `There are only 20 seats` |
| http://127.0.0.1:8000/room/5 | **503** | `No key is free` |

Two simple mistakes by a visitor, and the room is closed for everybody until you restart the app.

**What happened?** An `HTTPException` is an exception. FastAPI hands it to the paused `get_key`, and it appears at the `yield` line. So
Python never reaches the line after it.

Even bad input, such as `/room/abc`, loses a key here. Your function does not run, but `get_key` had already taken one.

**Why is this so hard to find?** Every single answer looks right. The trouble appears later, and for somebody else. A thing that is taken and
never given back is called a **leak**.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) uses `try` and `finally`:

```python
key = FREE_KEYS.pop()
try:
    yield key
finally:
    FREE_KEYS.append(key)
    print(f"{key} is back")
```

```bash
uv run uvicorn lessons.lesson_16_yield_dependencies.step3_better:app --reload
```

Visit the same four addresses again. The last one now gives 200. Then visit http://127.0.0.1:8000/room/13. That seat has a real mistake in
the code, so the status is 500. Scroll up in the terminal. Above the long error stands:

```text
key B is back
```

**The order is different after an error.** After a good visit, the answer goes out first, and then the key comes back. After an error, the key
comes back first, because the error passes through `get_key` on its way out. Only then is the 404 or 500 sent.

**Why it works:** there are many ways to leave a request, and `finally` stands on all of them.

### Three rules

**1. Take first, then `try`.** If the taking itself fails, there is nothing to give back.

**2. If you catch an error, raise it again.** Sometimes you want to do something only after an error:

```python
try:
    yield key
except RuntimeError:
    print("something went wrong in the room")
    raise
finally:
    FREE_KEYS.append(key)
```

`raise` alone means "raise the same error again". Without it, the visitor gets a 500, even if the error was only a 404. And the terminal shows
a **different** error, which begins with `Response not awaited`. The real reason is lost. If you ever see that message, look for an `except`
without a `raise`.

**3. Use `yield` only once** in a dependency.

### Several at once

If one dependency needs another, FastAPI gives them back in the opposite order: last taken, first returned. So a dependency can still use
the thing it needs while it cleans up:

```text
take the room
take the lamp
give back the lamp
give back the room
```

## 6. Make it fast

Here the question is not how fast it runs, but **how long the key is away**. After a good visit, the key comes back only when the answer has been sent. What if the visitor
has a slow phone?

[measure.py](measure.py) sends an answer that takes one second:

```bash
uv run python lessons/lesson_16_yield_dependencies/measure.py
```

On our computer (Python 3.14.4), one run gave:

| Way | The key was away for |
|---|---|
| Normal | 1,007.4 ms |
| `Depends(get_key, scope="function")` | 0.1 ms |

With `scope="function"`, the key comes back when your **function** ends, before the answer is sent. (This `scope` has nothing to do
with the `scope` of lesson 14. Here it means: how long do we keep the thing?) With two keys and slow visitors, that is a
very large difference.

Use it only if the answer no longer needs the thing. For our small answers, the normal way is fine: they are sent in an instant.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A dependency with `yield` | You must think about errors | When there is nothing to give back. Use `return` |
| The normal end, after the answer | The thing is away for longer | For long answers and scarce things. Consider `scope="function"` |
| `with` inside your function | You must write it in each function | When many functions need it. Then a dependency is better |

## What changed in the Smart Library

Nothing yet. The app lends nothing that must come back. In Part C, each request will borrow a database connection, and it will use exactly
this pattern.

## Remember

- Take, `try`, `yield`, `finally`, give back.
- Every `HTTPException` is also a way out of your function.
- A leak shows itself later, and to somebody else.
- If you catch an error, raise it again.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/dependencies/dependencies-with-yield.md`, about `finally`, `raise`, the order and `scope`
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 1,023.7 and 0.2 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
