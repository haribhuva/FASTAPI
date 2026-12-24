# Lesson 8: Your first API

After this lesson you can run the first real Smart Library API, try it in your browser, and
test it.

## 1. The problem

In lesson 6 we wrote a server by hand. For one simple answer we had to set the status, the
type, the length and the bytes ourselves. In lesson 7 we saw how easily such an answer can
mislead a client.

Now imagine fifty addresses. For each one, you repeat all that work. You also write a guide
for the people who will use your API. A week later you change the API and forget the guide. Now
the guide is wrong too.

We want to write only **our library's rules**, and let a tool do the rest.

## 2. First principles

For each request, a server has to do four things:

1. Read the method and the path.
2. Find the right function for them.
3. Run that function.
4. Turn the answer into JSON, with the right status code and headers.

Steps 1, 2 and 4 are the same in every API. Only step 3 is ours.

A **framework** is a set of code that does the common work and calls **your** functions at the
right moment. **FastAPI** is a framework for building APIs. **Uvicorn** is the server program
that listens on a port and passes each request to FastAPI.

```mermaid
flowchart LR
    A["Browser<br/>GET /books"] --> B["Uvicorn<br/>listens on the port"]
    B --> C["FastAPI<br/>finds the function"]
    C --> D["Your function<br/>gives back the books"]
    D --> E["FastAPI<br/>writes the JSON"]
    E --> A
```

**In the library:** Uvicorn is the front door. FastAPI is the receptionist who knows which
expert answers which question. Your functions are the experts.

**Where this picture stops being accurate:** a receptionist can guess what a visitor means.
FastAPI does not guess. If no function has that path, the answer is 404. If the path exists but
not with that method, the answer is 405, "Method Not Allowed".

## 3. Make it work

This is the heart of [step1_works.py](step1_works.py):

```python
from fastapi import FastAPI

app = FastAPI(title="Smart Library")


@app.get("/books")
def list_books() -> list[dict[str, str]]:
    """Show every book."""
    return BOOKS
```

| Part | Why it is there |
|---|---|
| `app = FastAPI(...)` | Makes one object that knows all our addresses. |
| `@app.get("/books")` | "When somebody asks `GET /books`, use the function below." |
| `-> list[dict[str, str]]` | What we promise to give back. FastAPI uses it, as you will see. |
| `return BOOKS` | An ordinary Python value. FastAPI turns it into JSON. |

The file also has `@app.get("/")`. A single `/` is the front page. Each `id` is text here, so that
every value fits `dict[str, str]`.

### Start it

```bash
uv run uvicorn lessons.lesson_08_first_api.step1_works:app --reload
```

- The part before `:` is the file, with dots for slashes. The part after it, `app`, is the name
  of the object in that file.
- `--reload` starts the server again whenever you save a change. Use it only while you are
  writing code.

You will see several lines. Look for this one:

```text
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

**The terminal now looks stuck. It is not.** The server is waiting for visitors, which is its
job. You know this address: it is your own computer, at port 8000.

**Four things to know about a running server:**

1. **Stop it** with **Ctrl+C**. The prompt comes back. Always stop one server before you start the
   next.
2. **To type other commands while it runs**, open a second terminal: **Terminal → New Terminal**.
   Check with `pwd` that you are in `backend`. The server keeps running in the first one.
3. **After you change the code**, press Ctrl+S, wait a moment, and refresh the browser page
   yourself. If the page keeps loading, you probably saved a mistake. Look at the terminal, repair
   the file, and save again. The server recovers by itself.
4. **If you see `address already in use`**, you probably have an older server running. Find its
   terminal and press Ctrl+C. If you cannot find it, add `--port 8001` to the end of the command, and
   use 8001 in your browser.

### Visit it

Open these in your browser:

| Address | What you get |
|---|---|
| http://127.0.0.1:8000/ | `{"message":"Welcome to the Smart Library"}` |
| http://127.0.0.1:8000/books | `[{"id":"1","title":"Dune"},{"id":"2","title":"Emma"}]` |
| http://127.0.0.1:8000/nothing | `{"detail":"Not Found"}`, with status 404 |

Look at the terminal. Uvicorn writes one line for each request:

```text
INFO:     127.0.0.1:49066 - "GET /books HTTP/1.1" 200 OK
```

**The status is at the end of this line.** Your browser does not show it, so look here. (49066 is the
browser's own port. It changes, and you can ignore it.)

### The guide that writes itself

Now open **http://127.0.0.1:8000/docs**. This page lists every address, with the notes you wrote
in `"""`. Click `GET /books`, then **Try it out**, then **Execute**. You are using your API from
its own guide. (The page loads its design from the internet, so it needs a connection.)

How does it know? FastAPI reads your decorators, type hints and notes. It writes a description
of your API in a standard form called **OpenAPI**. You can see it at
http://127.0.0.1:8000/openapi.json. The guide is made from your code, so it changes when
your code does.

When you finish, press **Ctrl+C** in the terminal to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has three small mistakes. These are the functions:

```python
@app.get("/books")
def list_books():
    BOOKS.copy()  # The mistake: the answer is never returned.


@app.get("/members")
def list_members():
    return ["Asha", "Ravi"]


@app.get("/members")  # The mistake: this address is already taken.
def list_new_members():
    return ["Meera"]


@app.get("/first-author")
def first_author():
    return BOOKS[0]["author"]  # The mistake: our books have no author.
```

`BOOKS[0]` is the first book, because Python counts from 0. Then `["author"]` asks for its author.
`.copy()` makes a second list. (Ignore the `ruff` line in the file. It is for a checking tool.)

```bash
uv run uvicorn lessons.lesson_08_first_api.step2_breaks:app --reload
```

This app has no front page, so start with `/books`. Read the status in the terminal:

| Address | Answer | Status |
|---|---|---|
| http://127.0.0.1:8000/books | `null` | 200 |
| http://127.0.0.1:8000/members | `["Asha","Ravi"]` | 200 |
| http://127.0.0.1:8000/first-author | `Internal Server Error` | 500 |

**Mistake 1: a forgotten `return`.** The function gives back `None`, which becomes `null`. The
status still says 200, "all is well". The client has no idea that something is wrong.

**Mistake 2: the same address twice.** The file has two functions for `GET /members`. FastAPI
uses the **first** one that matches. The second can never be reached. Even the guide
is fooled: `/docs` describes the **second** function, but the first one answers.

**Mistake 3: a crash.** We ask for a fact, `author`, that our books do not have. The visitor
sees only `Internal Server Error`. The traceback is in your terminal. It is long, because it
also lists FastAPI's own files. Read the last line, then look just above it for a file in `lessons/`:

```text
KeyError: 'author'
```

`KeyError` means "this dictionary has no such key".

Mistake 3 is actually the **kindest** of the three. It is loud, so you will repair it. Notice two
more good things. The visitor does not see your code, which would help an attacker. And the
server is still running: visit `/members` again, and it answers. One crash did not close the
library.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) repairs all three:

```bash
uv run uvicorn lessons.lesson_08_first_api.step3_better:app --reload
```

| Address | Answer |
|---|---|
| http://127.0.0.1:8000/members | `["Asha","Ravi"]` |
| http://127.0.0.1:8000/members/new | `["Meera"]` |
| http://127.0.0.1:8000/first-author | `{"author":"Frank Herbert"}` |

- Every function **returns** its answer.
- Each question has its **own** address: `/members` and `/members/new`.
- Every book has an author.

Press Ctrl+C to stop the server.

But how do we avoid making the same mistakes next month?

### Let type hints guard the door

In lesson 3 you learned that Python does not enforce type hints. **FastAPI does check them here.**
If you write `-> list[dict[str, str]]`, FastAPI compares your answer with that promise before it
sends it.

We tried the forgotten `return` again, this time **with** the type hint. Instead of `null` and
200, the visitor got a 500, and the terminal said:

```text
fastapi.exceptions.ResponseValidationError: 1 validation error:
  {'type': 'list_type', 'loc': ('response',), 'msg': 'Input should be a valid list', 'input': None}
```

A few more lines follow this one, so here the reason is a little **above** the end. The medium
exercise lets you see it yourself.

In plain words: "You promised a list, but you gave me `None`." A quiet wrong answer has become a
loud error that you can find.

### Test it without a browser

You do not want to click through every address after each change. **TestClient** sends requests to
your app inside a test. No server and no port are needed:

```python
from fastapi.testclient import TestClient

from lessons.lesson_08_first_api.step1_works import app

client = TestClient(app)


def test_the_book_list_is_shown() -> None:
    response = client.get("/books")
    assert response.status_code == 200
    assert response.json()[0] == {"id": "1", "title": "Dune"}
```

Here, `client.get` sends a `GET` request. `response.json()` reads the JSON body and gives you a Python
value.

Check both the status **and** the content. A test that checked only for 200 would have missed
mistake 1.

```bash
uv run pytest lessons/lesson_08_first_api
```

## 6. Make it fast

We skip this step. With two books, there is nothing useful to speed up. Lesson 19 is the first one
about the speed of an API.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A framework | You must learn its rules, and update it | A tiny program that is not a server |
| Checking every answer | A little time for each request | Very large answers, where the time can matter |
| Automatic docs | Everybody who can open the page sees your addresses | A private API on the open internet. Lesson 60 returns to this |
| Books in a Python list | Every change is lost when the server stops | Any real app. Part C adds a database |

## What changed in the Smart Library

The real project has begun. Open [app/main.py](../../app/main.py) and start it:

```bash
uv run uvicorn app.main:app --reload
```

In `app.main:app`, the first `app` is the folder, and the last is the object in the file.

In this lesson, it got `GET /` and `GET /books`. **The file already contains more**, because later
lessons add to it. You will understand the rest after lesson 9. Its tests are in
[app/test_main.py](../../app/test_main.py), and you run them with `uv run pytest app`. Press Ctrl+C
when you finish.

## Remember

- You write the rules. FastAPI does the common work. Uvicorn listens.
- `@app.get("/books")` connects an address to a function.
- A promise in a type hint turns a silent mistake into a loud one.
- Try your API at `/docs`.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/first-steps.md`
- `reference/fastapi/docs/en/docs/tutorial/response-model.md`, about checking answers
- `reference/fastapi/docs/en/docs/tutorial/testing.md`. It names the `httpx` package. The
  Starlette version we use prefers its newer form, `httpx2`, so we installed that.
- FastAPI's guide uses `async def`. We use `def` until lesson 13 explains the difference.
- All answers above came from running the three apps. [test_lesson.py](test_lesson.py) checks
  them. You do not need to read it yet.
