# Lesson 18: Routers, structure and lifespan

After this lesson you can split a growing app into files, and choose the right moment to open and close things.

## 1. The problem

The Smart Library is one file. Every lesson makes it longer. Books, members, searches and rules all stand in one long list.

Soon you will scroll for minutes to find a function. And two people cannot work well in the same file, as you saw with the merge conflict in
lesson 2.

There is a second problem. The app will soon need things that take time to open, such as a database. When should it open them? For every
visitor? When somebody reads the file? Who closes them?

## 2. First principles

### One file, one subject

Things that change together should live together. If you change how books work, you should not need to touch the members.

Then we need a direction: **the main file knows the parts, but the parts do not know the main file.**

```mermaid
flowchart TD
    M["main.py<br/>joins the parts"] --> B["books.py"]
    M --> C["members.py"]
    M --> E
    B --> E["errors.py"]
    C --> E
```

All arrows point down. No arrow goes back up. (The picture leaves out the settings.)

### Three moments

| Moment | How often | What belongs there |
|---|---|---|
| Python **reads** the file (import) | Once for each program or test run, even if no app starts | Only definitions: functions, classes, small values |
| The app **starts** and stops | Once | Opening and closing big, shared things |
| A **request** | Thousands of times | Things for one visitor |

The time from the start of the app to its stop is called its **lifespan**.

**In the library:** each department has its own room, and the front desk knows them all. The heating is switched on once in the morning, not for
each visitor.

**Where this picture stops being accurate:** the heating also works if somebody forgets to switch it off. A program that does not close things
may lose data.

## 3. Make it work

An **`APIRouter`** is a small group of routes. It works like `app`, but it cannot run alone. From [step1_works.py](step1_works.py):

```python
books = APIRouter(prefix="/books", tags=["books"])


@books.get("")
def list_books() -> list[str]:
    return ["Dune", "Emma"]


@books.get("/{book_id}")
def show_book(book_id: int) -> dict[str, int]:
    return {"book": book_id}
```

- `prefix="/books"` is put before every path of this router. So `""` means `/books`, and `"/{book_id}"` means `/books/{book_id}`.
- `tags` gives the group a heading in `/docs`.

The app then joins the groups:

```python
app = FastAPI(title="Two subjects")
app.include_router(books)
app.include_router(members)
```

```bash
uv run uvicorn lessons.lesson_18_structure.step1_works:app --reload
```

Visit http://127.0.0.1:8000/books and http://127.0.0.1:8000/members/3. Then open http://127.0.0.1:8000/docs, and look at the two headings.

Here both routers are in one file, so that you see everything at once. In a real project, each has its own file.

Press Ctrl+C to stop the server.

## 4. Make it break

### Mistake 1: a circle

The folder [circle](circle) splits an app into two files. `main.py` needs `books.py`, and `books.py` needs `app` from `main.py`:

```bash
uv run uvicorn lessons.lesson_18_structure.circle.main:app
```

The app does not start. The last line begins with:

```text
ImportError: cannot import name 'app' from partially initialized module
```

Follow Python step by step. It starts to read `main.py`. The first lines say "read `books.py`". That file says "give me `app` from `main.py`". But
Python has not reached the line that makes `app`. This is a **circular import**.

Python reads each file only once in a program. So it does not start `main.py` again, but uses the half-read one. A **module** is a Python file that has
been imported, and "partially initialized" means "only half read".

A router breaks the circle, because `books.py` no longer needs `app`. This is `books.py`:

```python
from fastapi import APIRouter

router = APIRouter(prefix="/books", tags=["books"])


@router.get("")
def list_books() -> list[str]:
    return ["Dune", "Emma"]
```

And this is `main.py`, in the same folder. The folder is called `library` here:

```python
from fastapi import FastAPI

from library import books

app = FastAPI(title="No circle")
app.include_router(books.router)
```

`from library import books` borrows a **whole file** from a folder. `books.router` then means "`router` from `books.py`". Each part can use the name
`router`, and nothing gets mixed up.

### Mistake 2: work at the wrong moment

[step2_breaks.py](step2_breaks.py) needs a catalogue that takes one second to open. It opens it in two bad places:

```python
CATALOGUE = open_catalogue()  # while Python reads the file


@app.get("/slow/{book_id}")
def show_from_new(book_id: int) -> dict[str, str | None]:
    return {"title": open_catalogue().get(book_id)}  # for every visitor
```

(`time.sleep(1)` pretends to be the slow opening. `.get(book_id)` gives the title, or `None` if there is none.)

First, only read the file. `-c` runs the short text behind it as a program:

```bash
uv run python -c "import lessons.lesson_18_structure.step2_breaks"
```

It prints `opening the catalogue ...` and makes you wait, although no app is running. Every test run that imports this file waits too. If the
catalogue is missing, even an unrelated test fails.

Now start the app:

```bash
uv run uvicorn lessons.lesson_18_structure.step2_breaks:app --reload
```

Visit http://127.0.0.1:8000/slow/1 a few times, and compare it with http://127.0.0.1:8000/fast/1. Every visitor of `/slow` waits a second.

`/fast` uses `CATALOGUE`, so its visitors do not wait. But that is no cure, because now every import waits.

Press Ctrl+C to stop the server.

## 5. Make it right

### Open at the start, close at the end

[step3_better.py](step3_better.py) uses a dependency with `yield`, as in lesson 16. Only one word is new:

```python
def open_catalogue() -> Iterator[dict[int, str]]:
    """Open the catalogue when the app starts, and close it when the app stops."""
    print("opening the catalogue ...")
    time.sleep(1)
    catalogue = {1: "Dune", 2: "Emma"}
    try:
        yield catalogue
    finally:
        catalogue.clear()
        print("the catalogue is closed")


Catalogue = Annotated[dict[int, str], Depends(open_catalogue, scope="lifespan")]
```

`scope="lifespan"` means: "keep this from the start of the app until its stop, and share it between all requests."

```bash
uv run uvicorn lessons.lesson_18_structure.step3_better:app
```

Visit http://127.0.0.1:8000/books/1 twice, and press Ctrl+C. The terminal shows the whole life of the catalogue. We left out some of Uvicorn's
lines:

```text
INFO:     Waiting for application startup.
opening the catalogue ...
INFO:     Application startup complete.
INFO:     127.0.0.1:33372 - "GET /books/1 HTTP/1.1" 200 OK
INFO:     127.0.0.1:33384 - "GET /books/1 HTTP/1.1" 200 OK
INFO:     Waiting for application shutdown.
the catalogue is closed
```

It opens once, before the first visitor. It closes once, after the last.

**The thing is shared.** All requests use the same dictionary. That is fine for reading. If requests also **change** it, two of them can disturb each
other. Lesson 20 shows how.

### Tests need `with`

`TestClient(app)` alone does not start the app's lifespan. Use it with `with`. Save this as `test_my_catalogue.py` in the folder of this lesson:

```python
from fastapi.testclient import TestClient

from lessons.lesson_18_structure.step3_better import app


def test_a_book_has_a_title() -> None:
    with TestClient(app) as client:
        assert client.get("/books/1").json() == {"title": "Dune"}
```

```bash
uv run pytest lessons/lesson_18_structure/test_my_catalogue.py
```

At the start of the block the app starts, and at the end it stops. Without `with`, you see a `DependencyScopeError`, which says that the dependency
"was not initialized".

### One rule for a whole group

Lesson 15 left a gap: you had to write the Sunday rule for each new function. A router can carry it for all its routes:

```python
loans = APIRouter(prefix="/loans", tags=["loans"], dependencies=[Depends(check_open)])
```

Every route written with `@loans` now follows the rule from its first day. A route written with `@app`, or on another router, does not. So put each new
route into the right group.

Add this test to the same file. As in lesson 15, it chooses a Sunday:

```python
from datetime import date

from fastapi.testclient import TestClient

from lessons.lesson_18_structure.step3_better import app, get_today


def a_sunday() -> date:
    return date(2026, 12, 27)


def test_no_loans_on_a_sunday() -> None:
    app.dependency_overrides[get_today] = a_sunday
    client = TestClient(app)
    borrowed = client.post("/loans/1")
    returned = client.delete("/loans/1")
    app.dependency_overrides.clear()
    assert borrowed.status_code == 409
    assert returned.status_code == 409
```

These two routes do not use the catalogue, so this test works without `with`.

**Why it works:** imports only go one way, so there is no circle. And every piece of work stands at its right moment: definitions at import, big
things at the start, small things in the request.

## 6. Make it fast

```bash
uv run python lessons/lesson_18_structure/measure.py
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4), one visitor waited:

| When we open the catalogue | Time for each request |
|---|---|
| For each request | 1,013.9 ms |
| Once, at the start | 9.3 ms |

The first number is the middle of 5 requests, and the second of 200. The cost has not disappeared: the start of the app takes a second longer. But no
visitor pays for it.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Many files | You must know where to look | In a small app. One file of a hundred lines is fine |
| Files by **subject** (`books.py`, `members.py`) | Some subjects overlap | In tiny apps, or if your team already does it another way |
| Files by **kind** (all models, all routes) | One change touches many files | In larger apps with many subjects |
| Opening at the start | A slower start, and memory used all the time | For things that are rarely needed |

You will also see an older way, `FastAPI(lifespan=...)` with a function. It still works. FastAPI's documentation now recommends the way we used.

## What changed in the Smart Library

The app now has one file for each subject:

| File | What it holds |
|---|---|
| [app/main.py](../../app/main.py) | Makes the app, and joins the parts |
| [app/books.py](../../app/books.py) | Everything about books |
| [app/members.py](../../app/members.py) | Everything about members |
| [app/errors.py](../../app/errors.py) | The errors and their answers |
| [app/settings.py](../../app/settings.py) | The settings |

No address and no answer has changed, and the tests prove it. In the tests, only the import lines are different. Changing the inside while the outside stays the same is called **refactoring**. This is
why we wrote tests first.

Open `app/main.py`. It is now short enough to read at a glance.

One line bends our rule. `app/books.py` reads the settings while Python reads the file, because the highest limit is part of a route's definition. That is
quick. But a bad setting now stops every import of `books.py`, not only the start of the app.

## Remember

- One file, one subject.
- The main file knows the parts. The parts do not know the main file.
- Importing a file should only define things.
- Open big things once, at the start.
- In tests, use `with TestClient(app) as client:` when the app opens something.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/bigger-applications.md`, about `APIRouter`
- `reference/fastapi/docs/en/docs/advanced/lifespan.md` and `testing-lifespan.md`, about `scope="lifespan"`
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 1,014.1 and 9.5 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
