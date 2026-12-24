# Lesson 15: Dependency injection

After this lesson you can share logic between functions without copying it, and replace a part of your app in a test.

## 1. The problem

The library is closed on Sundays. So "borrow a book" must first check the day. "Renew a book" must check it too. You copy the
lines.

Later, somebody adds "reserve a book", and forgets the check. Nobody notices until a Sunday.

A copied rule has no single home. Change it in one place, and the other copies stay old.

## 2. First principles

A function often needs something before it can start: a book, today's date, or the promise that the library is open. Such a thing is a
**dependency**. In lesson 1, a dependency was a package that yours needs. The idea is the same: something you need first.

There are two ways to get it:

- The function **fetches it itself**. Then every function must know how.
- The function **says what it needs**, and somebody hands it over. Then only one place must know how.

The second way is called **dependency injection**. "Injection" only means "handing it in from outside".

You already do this. When you write `limit: int`, you do not search the address yourself. You say what you need, and FastAPI hands it
over. Now we do the same with our own functions.

```mermaid
flowchart LR
    A["Request<br/>/books/1"] --> B["get_book<br/>find it, or answer 404"]
    B -->|the book| C["show_book"]
    B -->|the book| D["show_reading_time"]
```

**In the library:** the librarian at the reading table says "I need book 7". An assistant brings it. The librarian does not need to know
where the shelves are.

**Where this picture stops being accurate:** if an assistant finds nothing, the librarian decides what to do. In FastAPI, the dependency
itself can end the request, and your function never starts.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException


def get_book(book_id: int) -> dict:
    """Find the book from the path, or answer 404."""
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    return BOOKS[book_id]


@app.get("/books/{book_id}")
def show_book(book: Annotated[dict, Depends(get_book)]) -> dict:
    return book
```

Read the parameter in two parts, as in lesson 9:

- `dict` is the type of what we receive.
- `Depends(get_book)` is the note for FastAPI: "call `get_book` first, and hand me its answer".

We write `get_book` **without** brackets. We hand over the function itself. FastAPI calls it for each request.

`get_book` takes `book_id` from the path, just as a route function does. A dependency can use a path, a query, a header or a body.

**The names must match.** The gap in the address is `{book_id}`, and the parameter of `get_book` is `book_id`. If they differ, FastAPI looks for
the value after the `?`, and answers 422.

```bash
uv run uvicorn lessons.lesson_15_dependencies.step1_works:app --reload
```

| Visit | Status | Answer |
|---|---|---|
| http://127.0.0.1:8000/books/1 | 200 | `{"title":"Dune","pages":412}` |
| http://127.0.0.1:8000/books/1/reading-time | 200 | `{"hours":10}` |
| http://127.0.0.1:8000/books/9 | 404 | `{"detail":"Book not found"}` |
| http://127.0.0.1:8000/books/9/reading-time | 404 | `{"detail":"Book not found"}` |

The search and the 404 are written once, and both functions have them. The reading time is the number of pages divided by 40, and `round`
makes it a whole number.

So your own 404 can now come from a dependency too, **before** your function starts. Remember this when you use the table of lesson 14.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) copies the Sunday rule:

```python
if date.today().weekday() == SUNDAY:
    raise HTTPException(status_code=409, detail="The library is closed today")
```

`from datetime import date` brings the type `date` from Python's own package. `date.today()` is today's date. `.weekday()` turns it into a number: Monday is 0, and Sunday is 6.
Status **409** means "this does not fit the present situation".

The rule is in `borrow` and in `renew`. It is missing in `reserve`. On a Sunday, the three answer like this:

| Request | Status on a Sunday |
|---|---|
| `POST /books/1/borrow` | 409 |
| `POST /books/1/renew` | 409 |
| `POST /books/1/reserve` | **200** |

To try it, start the app, open http://127.0.0.1:8000/docs, and use **Try it out**:

```bash
uv run uvicorn lessons.lesson_15_dependencies.step2_breaks:app --reload
```

If today is not a Sunday, all three answer 200. **That is the second problem.** The mistake shows itself on one day
in seven. A normal test cannot choose the day, because the function fetches the date itself.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) gives the date and the rule one home each:

```python
def get_today() -> date:
    """Return today's date. A test can replace this function."""
    return date.today()


Today = Annotated[date, Depends(get_today)]


def check_open(today: Today) -> None:
    """Refuse the request on a Sunday."""
    if today.weekday() == SUNDAY:
        raise HTTPException(status_code=409, detail="The library is closed today")
```

Three things are new:

**A name for a long hint.** `Today` is only a shorter name for `Annotated[date, Depends(get_today)]`. Now we can write `today: Today`.

**A dependency can need another dependency.** `check_open` needs the date, so it asks for it in the same way. FastAPI follows the chain.

**A check without an answer.** `check_open` gives nothing back. So we do not need a parameter for it. We name it in the decorator. `dependencies` takes a **list**, because there can be several checks:

```python
ONLY_WHEN_OPEN = [Depends(check_open)]


@app.post("/books/{book_id}/reserve", dependencies=ONLY_WHEN_OPEN)
def reserve(book_id: int) -> dict[str, str]:
    return {"message": f"Book {book_id} is waiting for you"}
```

### Each request, once

`borrow` needs today's date, and `check_open` needs it too. FastAPI calls `get_today` **once** for one request, and hands the same answer
to both. For the next request, it calls it again.

### Choosing the day in a test

Save this as `test_my_sunday.py` in the folder of this lesson:

```python
from datetime import date

from fastapi.testclient import TestClient

from lessons.lesson_15_dependencies.step3_better import app, get_today

client = TestClient(app)


def a_sunday() -> date:
    return date(2026, 12, 27)


def test_nobody_can_reserve_on_a_sunday() -> None:
    app.dependency_overrides[get_today] = a_sunday
    response = client.post("/books/1/reserve")
    app.dependency_overrides.clear()
    assert response.status_code == 409
```

```bash
uv run pytest lessons/lesson_15_dependencies/test_my_sunday.py
```

- `date(2026, 12, 27)` is a date you choose: year, month, day. That day is a Sunday.
- `client.post` sends a `POST`, as `client.get` sends a `GET`.
- `app.dependency_overrides` is a dictionary. The label is the function itself, without brackets. It says: "when somebody asks for **this**
  function, call **that** one instead."
- `.clear()` empties the dictionary. Without it, the next test would still live on a Sunday.

**Why it works:** the rule has one home, so it cannot disagree with itself. The date is handed in from outside, so a test can hand in
another one.

**One gap remains:** you must still write `dependencies=ONLY_WHEN_OPEN` for each new function. Lesson 18 shows how to write it once for a
whole group.

## 6. Make it fast

Dependencies are functions that run for every request. [measure.py](measure.py) adds three of them that do almost nothing:

```bash
uv run python lessons/lesson_15_dependencies/measure.py
```

On our computer (6 cores, 14 GB of memory, power-saving mode, Python 3.14.4), the middle of 9 rounds was:

| Dependencies | Time for each request |
|---|---|
| None | 0.26 ms |
| 3 with `async def` | 0.41 ms |
| 3 with `def` | 2.52 ms |

The reason is the one from lesson 14: each normal `def` makes a trip to a helper thread. It is the trip that costs time, not the work.

So a tiny dependency that **never waits** may be `async def`. If it waits for something, or if you are not sure, keep `def`. Two
milliseconds are cheap. A frozen server is not.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| `Depends` | You must look in another place to see what happens | For a helper that needs nothing from the request, and that no test must replace. Just call the function |
| A chain of dependencies | A long chain is hard to follow | When you need more than two or three steps, look for a simpler design |
| `dependency_overrides` | The test does not run the real part | Test the real part too, in a test of its own |

## What changed in the Smart Library

"Find the book or answer 404" now lives in one function in [app/main.py](../../app/main.py), and "find the member" in another:

```python
AskedBook = Annotated[Book, Depends(get_book)]
```

So a new function costs very little. This one replaces all the facts of a book:

| Request | What it does |
|---|---|
| `PUT /books/1` | Replaces the facts of book 1. A number that no book has gives 404 |

Start it with `uv run uvicorn app.main:app --reload`, open http://127.0.0.1:8000/docs, and send this to `PUT /books/{book_id}` with
`book_id` 1:

```json
{"title": "Persuasion", "author": "Jane Austen", "pages": 249}
```

The status is 200. Send it again, and nothing more changes, as lesson 7 promised for `PUT`.

`PUT` replaces **everything**. We left out `copies`, so it becomes 1, its normal value, whatever it was before. Press Ctrl+C when you finish.

## Remember

- Say what you need. Let somebody hand it over.
- `Depends(get_book)`, without brackets after `get_book`.
- A dependency can end the request before your function starts.
- What is handed in can be replaced in a test.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/dependencies/`: `index.md`, `sub-dependencies.md` and
  `dependencies-in-path-operation-decorators.md`
- `reference/fastapi/docs/en/docs/advanced/testing-dependencies.md`, about `dependency_overrides`
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 0.26, 0.41 and 2.55 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour, including the Sunday mistake. You do not need to read it yet.
