# Lesson 17: Error handling

After this lesson you can give visitors errors that help them, and keep the private details for yourself.

## 1. The problem

The library's database is down. A visitor wants to borrow a book, and sees this:

```text
cannot reach postgresql://library:not-a-real-password@10.0.0.5/loans
```

The visitor cannot do anything with it. But a thief can: it shows the kind of database (`postgresql`), the name with which
our app logs in (`library`), the password, and the address (`10.0.0.5`).

An error has **two readers**, and they need different things:

- The **visitor** wants to know: what can I do now?
- **You** want to know: what exactly went wrong, and where?

## 2. First principles

There are two kinds of errors.

| Kind | Example | Where is the problem? | Status |
|---|---|---|---|
| **Expected** | This book does not exist | In the request: it does not fit | 4xx |
| **Unexpected** | The database does not answer | On our side | 5xx |

(Most 5xx errors are unexpected. The 503 of lesson 16 was planned: we knew that keys can run out.)

For an expected error, say clearly what is wrong. For an unexpected one, say only "something went wrong on our side", and write the details
where **you** can read them.

One more idea. In Python, an exception travels upwards until somebody catches it. So the code that **notices** a problem need not be the code
that **answers** the visitor. We can write all the answers in one place.

```mermaid
flowchart LR
    A["find_title<br/>raises BookNotFoundError"] --> B["show_book<br/>does not catch it"]
    B --> C["The error handler<br/>makes the 404 answer"]
    C --> D["Visitor"]
```

**In the library:** the person in the cellar only calls "it is not here!" The person at the desk turns that into a polite answer.

**Where this picture stops being accurate:** a person could forget to pass the message on. An exception always travels on by itself.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
class BookNotFoundError(Exception):
    """There is no book with this number."""


@app.exception_handler(BookNotFoundError)
def answer_book_not_found(request: Request, error: BookNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"code": "book_not_found", "detail": "Book not found"},
    )
```

- `class BookNotFoundError(Exception)` makes our own kind of exception. It starts from Python's `Exception`, as `NewBook` starts from
  `BaseModel`. The text is enough, so the class needs no other lines.
- `@app.exception_handler(...)` says: "if this exception reaches the top, call this function". Such a function is an **exception handler**.
- FastAPI hands it the request and the error. `JSONResponse` is an answer that you build yourself. `Request` comes from `fastapi`, and
  `JSONResponse` from `fastapi.responses`.

Now any function can say what is wrong, without knowing anything about the web:

```python
def find_title(book_id: int) -> str:
    """Find a title. This function knows nothing about the web."""
    if book_id not in BOOKS:
        raise BookNotFoundError
    return BOOKS[book_id]
```

`raise BookNotFoundError` has no brackets. Python then makes the object for us.

```bash
uv run uvicorn lessons.lesson_17_errors.step1_works:app --reload
```

Visit http://127.0.0.1:8000/books/9. The status is 404, and the answer is:

```json
{"code": "book_not_found", "detail": "Book not found"}
```

`detail` is for people. `code` is for programs. You can improve the sentence later, and no program breaks, because the code stays the same.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) treats errors badly, in three common ways.

```bash
uv run uvicorn lessons.lesson_17_errors.step2_breaks:app --reload
```

Visit http://127.0.0.1:8000/books/9. Then use http://127.0.0.1:8000/docs to send `POST /books/{book_id}/borrow` with 9, and with 1:

| Request | Status | Answer |
|---|---|---|
| `GET /books/9` | **200** | `{"error":"Book not found"}` |
| `POST /books/9/borrow` | **500** | `{"detail":"404: Book not found"}` |
| `POST /books/1/borrow` | 500 | `{"detail":"cannot reach postgresql://library:not-a-real-password@10.0.0.5/loans"}` |

**1. An error with status 200.** Programs look at the status first. This one says "all is well".

**2. A 404 becomes a 500.** The code is:

```python
try:
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    save_loan(book_id)
except Exception as error:
    raise HTTPException(status_code=500, detail=str(error)) from error
```

`except Exception` catches **nearly everything**, also our own `HTTPException`. So the visitor's small mistake looks like our failure.
(`from error` only tells Python which error came first.)

(`ConnectionError` in this file is Python's own name for a failed connection.)

**3. Private details go out.** `str(error)` is the text of the error, and the visitor gets all of it.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) has three handlers, and no `try` at all in its functions.

### Expected errors: a small family

```python
class LibraryError(Exception):
    """A problem that a visitor can understand."""

    status_code = 400
    code = "library_error"
    detail = "The library cannot do this"


class BookNotFoundError(LibraryError):
    status_code = 404
    code = "book_not_found"
    detail = "Book not found"
```

`BookNotFoundError` starts from `LibraryError`, and changes three values. These values belong to the class, so all its objects share
them. In lesson 4 that was dangerous for a list. Here it is safe, because nobody changes them.

One handler answers the **whole family**, because a `BookNotFoundError` is also a `LibraryError`:

```python
@app.exception_handler(LibraryError)
def answer_library_error(request: Request, error: LibraryError) -> JSONResponse:
    return JSONResponse(
        status_code=error.status_code,
        content={"code": error.code, "detail": error.detail},
    )
```

A new kind of error needs only a new small class.

### Bad input: do not repeat it

Lesson 11 showed that a 422 can repeat a password. FastAPI raises a `RequestValidationError` for bad input, so we can answer it ourselves. Import it from
`fastapi.exceptions`:

```python
@app.exception_handler(RequestValidationError)
def answer_bad_input(request: Request, error: RequestValidationError) -> JSONResponse:
    """Say what is wrong, but do not repeat what the visitor sent."""
    problems = []
    for problem in error.errors():
        problems.append({"where": problem["loc"], "problem": problem["msg"]})
    ...
```

We take only the place and the message, and leave the value out. If you write your own validator, as in lesson 10, do not put the refused value in
its message.

### Surprises: a number for the visitor, the details for us

```python
logger = logging.getLogger("library")


@app.exception_handler(Exception)
def answer_surprise(request: Request, error: Exception) -> JSONResponse:
    """Give the visitor a number, and keep the details in our own log."""
    error_id = uuid.uuid4().hex[:8]
    logger.error("error %s in %s %s", error_id, request.method, request.url.path)
    ...
```

- `uuid.uuid4().hex[:8]` makes eight random characters, such as `02e2c5d2`. The package `uuid` comes with Python.
- A **log** is the diary of a program. `logging` comes with Python too, and `getLogger("library")` gives us a writer with the name `library`. `logger.error(...)` writes one line into it, and here it goes to the terminal. Python puts the values in
  the place of each `%s`: the number, the method and the path.

Our line holds only the number, not the reason. After our handler has answered, the error travels on to Uvicorn, which prints it in full.

This handler is only the last safety net. It gets an error when no other handler fits.

### Try it

```bash
uv run uvicorn lessons.lesson_17_errors.step3_better:app --reload
```

| Request in `/docs` | Status | Answer |
|---|---|---|
| `POST /books/9/borrow` | 404 | `{"code":"book_not_found","detail":"Book not found"}` |
| `POST /books/2/borrow` | 409 | `{"code":"book_already_lent","detail":"Somebody else has this book"}` |
| `POST /books/1/borrow` | 500 | `{"code":"internal_error","detail":"Something went wrong on our side","error_id":"02e2c5d2"}` |

Your last code will be different. Look for it in the terminal:

```text
error 02e2c5d2 in POST /books/1/borrow
```

Scroll up to find it. Below it stands the full error, and its **last line** gives the reason. A visitor can now say "my number is 02e2c5d2", and
you know where to look.

Now send this to `POST /members`:

```json
{"password": "short-one"}
```

The answer names both problems, but `short-one` is not in it.

**One thing to know:** the terminal still shows the password from the database's message. A log is private, but not every person who reads logs
should see passwords. Lesson 67 comes back to this.

Press Ctrl+C to stop the server.

**Why it works:** expected errors carry their own answer. Everything else falls into one net, which says little to the visitor and much to you.

### What we have not changed

- `HTTPException`, unknown pages and wrong methods still use FastAPI's own answer, `{"detail": ...}`, without a `code`.
- `/docs` still describes FastAPI's old 422. Our handler changes the answer, not the documentation.

## 6. Make it fast

We skip this step. Errors should be rare, and their speed does not matter here. What matters is how fast **you** find the reason, and the
number in the log helps with that.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Your own exceptions and handlers | You must look in another place to see the answer | In a very small app. `HTTPException` is enough there |
| One shape for our own errors | You must keep to it, because programs depend on it | Hardly ever. Decide early |
| A net for `Exception` | It can hide that something is wrong | Never leave out the line in the log |
| `try` and `except` in a function | More lines | Use it only if you can **do** something about the error, such as trying again |

## What changed in the Smart Library

A new file, [app/errors.py](../../app/errors.py), holds the family of errors and the three handlers. In
[app/main.py](../../app/main.py), `get_book` now says `raise BookNotFoundError`, and one line connects everything:

```python
add_error_handlers(app)
```

Inside, `app.add_exception_handler(LibraryError, answer_library_error)` does the same as the decorator. We need this form because the handlers
live in another file, which has no `app`.

Start it with `uv run uvicorn app.main:app --reload`, and visit http://127.0.0.1:8000/books/999999. The answer now has a `code`. Press Ctrl+C when
you finish.

In lesson 14 you knew a refused input by the **list** in `detail`. In our app, the list is now in `errors`, and the `code` is `bad_input`.

## Remember

- An error has two readers. The visitor gets help, and you get the details.
- 4xx: something in the request does not fit. 5xx: the problem is on our side.
- Never send `str(error)` to a visitor.
- Inside a function, catch an error only if you can do something about it. The last net is the exception.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/handling-errors.md`, about handlers and `RequestValidationError`
- The installed Starlette 1.11.2: `ServerErrorMiddleware` answers with our handler, and then raises the error again, so that the server can log it
- All answers came from real runs. [test_lesson.py](test_lesson.py) checks them. You do not need to read it yet.
