# Lesson 14: Under FastAPI: a request's full journey

After this lesson you can say what Uvicorn, ASGI, Starlette, Pydantic and FastAPI each do, and where to look when something goes
wrong.

## 1. The problem

You write a function of three lines, and it answers visitors from anywhere. Something in between does a lot of work for you.

That is pleasant until something breaks. Did the request reach your app? Who sent that 422, when your function never ran? If you
do not know the road, you cannot say where the traveller got lost.

## 2. First principles

In lesson 6 we saw that a request arrives as bytes. Your function wants a book number, and gives back a book. So somebody must do
these jobs:

1. Listen on the port, and turn bytes into a request.
2. Find the right function for the path.
3. Check the input.
4. Run the function.
5. Turn the result into JSON, and send it.

No single program does everything. Each part has its own job:

| Part | Its job |
|---|---|
| **Uvicorn** | Listens on the port. Turns bytes into a request, and the answer into bytes |
| **ASGI** | Not a program, but an **agreement**: how a server and an app talk to each other |
| **Starlette** | Finds the function for a path. Gives us tools for requests, answers and errors |
| **Pydantic** | Checks the data on the way in and on the way out |
| **FastAPI** | Joins them. Reads your type hints, and makes the page `/docs` |

FastAPI is built **on top of** Starlette. A FastAPI app is a Starlette app with more abilities. In lesson 8 we said that FastAPI finds
the function. More exactly, it uses Starlette for that.

```mermaid
flowchart LR
    A["Browser"] -->|bytes| B["Uvicorn"]
    B -->|ASGI| C["Starlette<br/>finds the path"]
    C --> D["FastAPI + Pydantic<br/>check the input"]
    D --> E["Your function"]
    E --> F["FastAPI + Pydantic<br/>check the answer"]
    F -->|ASGI| B
```

Why have an agreement at all? Because of it, any ASGI server can run any ASGI app. You can change the server, and keep your app.

**In the library:** the doorman (Uvicorn) lets people in. The sign in the hall (Starlette) shows them the right desk. A clerk checks
the form (Pydantic). The librarian (your function) does the real work.

**Where this picture stops being accurate:** these are not four people working at the same time. For one request, they are
functions that call each other, one after another.

## 3. Make it work

What is the smallest thing that Uvicorn can run? [step1_works.py](step1_works.py) uses no framework at all. This is a shorter form
of it:

```python
async def app(scope, receive, send):
    book = BOOKS.get(scope["path"].removeprefix("/books/"))
    ...
    await send({"type": "http.response.start", "status": 200, "headers": [...]})
    await send({"type": "http.response.body", "body": json.dumps(book).encode()})
```

This is the heart of the agreement. An ASGI app is one `async` function with three parameters:

- **`scope`** is a dictionary with the facts about the request, such as `method` and `path`.
- **`receive`** is a function. Each `await receive()` gives the next piece of the body. Its `more_body` is `True` while more pieces
  follow.
- **`send`** is a function. First you send the status and the headers, and then the body.

`text.removeprefix("/books/")` gives the text without that beginning. So `/books/1` becomes `1`.

`.encode()` turns text into bytes. It is the opposite of `.decode()` from lesson 6. The headers are a list of pairs, and both parts of a
pair are bytes: `[(b"content-type", b"application/json")]`. The names `http.response.start` and `http.response.body` belong to the
agreement, so copy them exactly.

The file starts with one more check:

```python
if scope["type"] != "http":
    return
```

Uvicorn also calls the app once when the server starts. That is not a request, so we do nothing.

```bash
uv run uvicorn lessons.lesson_14_request_journey.step1_works:app --reload
```

Visit http://127.0.0.1:8000/books/1 and then http://127.0.0.1:8000/books/9. You get a book, and then a 404. The terminal shows what
Uvicorn handed over:

```text
Uvicorn gave us: GET /books/1
```

There is no `/docs` page here. That page comes from FastAPI. This small app also does not look at the method. You add that in the
exercises.

Press Ctrl+C to stop the server.

## 4. Make it break

If it is that simple, why use a framework? [step2_breaks.py](step2_breaks.py) takes a new book by hand:

```python
message = await receive()
book = json.loads(message["body"])
answer = {"title": book["title"], "pages": book["pages"]}
```

Start it:

```bash
uv run uvicorn lessons.lesson_14_request_journey.step2_breaks:app --reload
```

Leave it running. In a **second** terminal, in the `backend` folder, run a small program that sends four books:

```bash
uv run python lessons/lesson_14_request_journey/send_books.py
```

```text
a good book: 201
an empty title: 201
no pages: 500
a very long title: 500
```

This program always uses port 8000. If your server uses another port, change `ADDRESS` in the file.

- **The empty title** is accepted. Nobody checked it.
- **The missing pages** crash our app with a `KeyError`. The visitor made the mistake, but 500 says that **we** did.
- **The very long title** is a good JSON body, and it still fails. The first terminal says `JSONDecodeError: Unterminated string`.
  You find it in the last line of the last long error.

The last one is the nasty one. A large body arrives in **several pieces**, and our code took only the first. This works in every small
test, and fails when real visitors send more.

Press Ctrl+C in the first terminal.

## 5. Make it right

[step3_better.py](step3_better.py) gives the hard parts to FastAPI. It also puts a small wrapper around the app, which prints what
passes. It works like the decorators of lesson 4: it does something extra, and then calls the real app.

We also added a small check of our own, which prints step 3. `AfterValidator(show_title)` calls our function `show_title` after Pydantic's
own checks of the title.

You do not need to write such things. Run the app, and read the journey:

```bash
uv run uvicorn lessons.lesson_14_request_journey.step3_better:app --reload
```

In the second terminal, run `send_books.py` again:

```text
a good book: 201
an empty title: 422
no pages: 422
a very long title: 201
```

The first terminal shows the journey of the good book. We left out Uvicorn's own line:

```text
1. Uvicorn calls us: POST /books           [event loop]
2. A piece of the body: 31 bytes           [event loop]
3. Pydantic checks the title               [event loop]
4. Our function runs                       [helper thread]
5. The answer starts: status 201           [event loop]
6. The body of the answer: 23 bytes        [event loop]
```

Now compare the others:

- **The empty title** has no step 3 and no step 4. Pydantic found the text too short, so our own check and our function never ran.
- **The very long title** has step 2 more than once. FastAPI collected all the pieces before it looked at the JSON.

### What does "helper thread" mean?

Most of the journey happens in the event loop of lesson 13. But our function is a normal `def`. It cannot give the turn back, so it
could freeze everybody. FastAPI therefore hands it to a **helper thread**, a second line of work beside the event loop. An `async def`
function would run in the event loop itself. Lesson 20 explains when to choose which.

### Where do I look?

| What you see | Where it stopped |
|---|---|
| The browser cannot connect | Before Uvicorn: wrong port, or the server is not running |
| 404 with `"Not Found"` | Starlette found no function for this path |
| 405 | Starlette found the path, but not this method |
| 422 with a **list** in `detail` | FastAPI could not read the JSON, or Pydantic refused the data. Your function did not run |
| 422 with **your own** message | Your function ran, and raised it, as in lesson 9 |
| 404 with **your own** message | Your function ran, and raised it |
| 500 | Your code, or the check of your answer, failed. Read the end of the error in the terminal |

**Why it works:** every part has one job and a clear border. So you can ask at each border, "did it get this far?"

## 6. Make it fast

What does each part cost? [measure.py](measure.py) calls four apps directly, without any network. Each gives the same small book.

```bash
uv run python lessons/lesson_14_request_journey/measure.py
```

On our computer (6 cores, 14 GB of memory, power-saving mode, Python 3.14.4), the middle of 9 rounds was:

| App | Time for each request |
|---|---|
| ASGI by hand | 6.1 microseconds |
| Starlette | 66.1 microseconds |
| FastAPI, `async def` | 360.8 microseconds |
| FastAPI, `def` | 1,838.3 microseconds |
| One trip to a helper thread, alone | 563.4 microseconds |

FastAPI with `async def` costs about 0.4 of a millisecond. For that you get checks, clear errors and documentation.

**Why is `def` slower?** FastAPI uses the helper thread twice: once for your function, and once to check its answer. The last row
shows what one such trip costs here. On a computer that is not saving power, a trip is usually shorter.

**Do not change your functions because of this table.** The difference is about one and a half milliseconds. If a `def` function waits
for something and you make it `async def`, you can freeze every visitor. Lesson 19 shows how much worse that is.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| FastAPI | A little time for each request, and more parts to know | Hardly ever, for an API like ours |
| Starlette alone | You write the checks and the documentation yourself | When visitors send data that must be checked |
| ASGI by hand | You must know every rule, such as bodies in pieces | In real apps. It is for learning, and for special tools |

## What changed in the Smart Library

Nothing. But now you know what happens before and after each of its functions.

## Remember

- Uvicorn listens. Starlette finds the function. Pydantic checks. FastAPI joins them.
- ASGI is an agreement: `scope`, `receive` and `send`.
- A 422 with a list in `detail` means that your function never ran.
- A large body arrives in pieces.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/features.md`, about Starlette and Pydantic
- `reference/fastapi/fastapi/routing.py`: `run_endpoint_function` and `serialize_response` use the helper thread for a normal `def`
- The installed source of Starlette 1.11.2 and Uvicorn 0.58.0
- All answers and numbers came from real runs. An earlier run of [measure.py](measure.py) gave 6.2, 68.0, 363.7 and 1,885.6
  microseconds.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
