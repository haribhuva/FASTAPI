# Lesson 9: Path, query, body, header and cookie inputs

After this lesson you can choose the right place for each piece of information in a request.

## 1. The problem

A visitor says "book". Which book? All books? The first ten? A new book to add? In which
language should we answer?

A request can carry that information in five places. If you choose the wrong place, things go
wrong quietly. A password may be written in a **log**, the
written record of what a program did. One visitor may ask for the whole
library at once.

## 2. First principles

Think about what each piece of information is **for**:

| The question it answers | Place | Example |
|---|---|---|
| **Which thing?** | **Path** | `/books/2` |
| **How should I narrow down the list?** | **Query** | `/books?word=e&limit=1` |
| **What new data are you sending?** | **Body** | `{"title": "Persuasion"}` |
| **What about you or your program?** | **Header** | `Accept-Language: hi`, or `User-Agent`, the name of your program |
| **What did we ask your browser to remember?** | **Cookie** | `favourite_shelf=history` |

- The **query** is the part of an address after `?`. It holds pairs such as `limit=1`, with `&`
  between them.
- A **cookie** is a small piece of text that a server gives to a browser. The browser sends it
  back with later requests to that server, until it expires. This is how an app can recognise you,
  although HTTP itself does not remember. A later lesson sets one.

**In the library:** the path is the shelf label. The query is "only the thin ones, please". The
body is a parcel you hand over. Headers are what the librarian notices about you, such as your
language. A cookie is a card that the library gave you last time.

**Where this picture stops being accurate:** a librarian can see who you are. A server sees only
what the client writes. **Anyone can write any header or cookie they like.** Never trust them
without a check.

## 3. Make it work

Here are parts of [step1_works.py](step1_works.py).

### Path

```python
@app.get("/books/{book_id}")
def show_book(book_id: int) -> dict[str, str]:
    return {"title": BOOKS[book_id]}
```

`{book_id}` in the address is a gap to fill. FastAPI puts what the visitor wrote there into the
parameter with the **same name**. It arrives as text, and the hint `int` makes FastAPI turn it
into a whole number.

### Query

```python
@app.get("/books")
def search_books(word: str = "", limit: int = 10) -> list[str]:
```

These names are **not** in the address, so FastAPI looks for them after the `?`. The values after
`=` are used when the visitor leaves them out. They are called **default values**. A name **without** a
default must be sent, or the visitor gets a 422.

Some Python that the search uses:

| Python | Meaning |
|---|---|
| `BOOKS.values()` | All the values of a dictionary, without the keys |
| `title.lower()` | The same text in small letters, so that `E` and `e` match |
| `word in title` | "Does this text appear inside that text?" |
| `found[:limit]` | The first items of a list. `found[:10]` is the first ten |

### Body

```python
@app.post("/books", status_code=201)
def add_book(title: Annotated[str, Body(embed=True)]) -> dict[str, int]:
```

`Annotated[str, Body(...)]` means "this is text, **and** here is a note for FastAPI: look in the
body". The note can also be `Header()`, `Cookie()`, `Query()` or `Path()`. `embed=True` means that the body has a label: `{"title": "Persuasion"}`. (With two or more body
values, FastAPI adds the labels by itself.) In the next
lesson, we find a neater way for larger bodies.

`status_code=201` says "Created", as we planned in lesson 7.

### Header and cookie

```python
@app.get("/greeting")
def greet(
    accept_language: Annotated[str, Header()] = "en",
    favourite_shelf: Annotated[str, Cookie()] = "none yet",
) -> dict[str, str]:
```

Header names contain `-`, but Python names cannot. So FastAPI turns `accept_language` into
`accept-language` for you.

### Try it

```bash
uv run uvicorn lessons.lesson_09_inputs.step1_works:app --reload
```

Type the `GET` addresses in your browser, after `http://127.0.0.1:8000`. The address bar can send only
`GET` requests, so for `POST /books` use **Try it out** at http://127.0.0.1:8000/docs.

| Request | Answer | Status |
|---|---|---|
| `GET /books?word=e` | `["Dune","Emma"]` | 200 |
| `GET /books?word=e&limit=1` | `["Dune"]` | 200 |
| `GET /books/2` | `{"title":"Emma"}` | 200 |
| `GET /books/two` | see below | 422 |
| `GET /greeting` | your browser's languages, and `none yet` | 200 |
| `POST /books` with `{"title": "Persuasion"}` | `{"id":4}` | 201 |

The new book stays until the server restarts, so later answers can differ from this table. The `/docs`
page cannot send cookies. A test can, as [test_lesson.py](test_lesson.py) shows:

```python
client = TestClient(app, cookies={"favourite_shelf": "history"})
```

For `/books/two`, FastAPI refuses, because `two` is not a whole number:

```json
{"detail": [{"type": "int_parsing", "loc": ["path", "book_id"],
  "msg": "Input should be a valid integer, unable to parse string as an integer",
  "input": "two"}]}
```

`loc` is short for "location". It says where the problem is: in the path, at `book_id`. Your
function never ran.

Remember lesson 3, where `"3"` became a fee of 33333? Here the type hint stops such nonsense at
the front desk.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) has a library with 100,000 books, and four mistakes:

```bash
uv run uvicorn lessons.lesson_09_inputs.step2_breaks:app --reload
```

**Mistake 1: the wrong order.** Visit `/books/newest`. You get a 422 that complains about
`book_id`. FastAPI checks addresses from **top to bottom**. `/books/{book_id}` comes first, and
its gap accepts anything, even `newest`.

**Mistake 2: a missing book is a crash.** Visit `/books/999999`. You get 500, "we have a problem". But
the problem is the visitor's: there is no such book. It should be 404.

**Mistake 3: no highest limit.** Visit `/books?limit=1000000`. One short request makes the server
send **1,288,896 bytes**. Many visitors like that can keep a server busy.

It gets stranger. Visit `/books?limit=-1`. You receive 99,999 books. In Python, `[:-1]` means
"everything except the last one". Nobody planned that.

**Mistake 4: a password in the address.** Visit
`/login?name=asha&password=not-a-real-password`. It works. Now look at the terminal:

```text
INFO:     127.0.0.1:34450 - "GET /login?name=asha&password=not-a-real-password HTTP/1.1" 200 OK
```

**The password is in the log**, for anyone who can read it. Your browser's history has it too.

Press Ctrl+C to stop.

## 5. Make it right

Start [step3_better.py](step3_better.py), and try the same addresses again:

```bash
uv run uvicorn lessons.lesson_09_inputs.step3_better:app --reload
```

| Address | Answer | Status |
|---|---|---|
| `/books/newest` | `{"title":"Book 100000"}` | 200 |
| `/books/999999` | `{"detail":"Book not found"}` | 404 |
| `/books?limit=1000000` | a clear refusal | 422 |
| `/login?name=asha&password=x` | `{"detail":"Method Not Allowed"}` | 405 |

**1. Fixed addresses first.** `/books/newest` is now written above `/books/{book_id}`.

**2. An honest 404:**

```python
if book_id not in BOOKS:
    raise HTTPException(status_code=404, detail="Book not found")
```

`HTTPException` is an exception that FastAPI understands. It stops your function and sends that
status and that message.

The file also uses `Path(ge=1)`, which says that a book number must be 1 or more. So `/books/0` gives a
422. (This `Path` comes from FastAPI. It is not the `Path` for files from lesson 5.)

**3. Clear limits:**

```python
limit: Annotated[int, Query(ge=1, le=100)] = 10
```

`ge` is short for "greater than or equal to", and `le` for "less than or equal to". So the limit
must be from 1 to 100. Asking for 1,000,000 now gives 422 and
`Input should be less than or equal to 100`.

**4. The password goes in the body**, with `POST`. The old address answers 405, because it no longer
accepts `GET`. Try `POST /login` from `/docs`, then look at the terminal. Uvicorn's log shows the address,
but not the body.

This is only one part of a safe login. The password must also travel over HTTPS, and never be
stored as plain text. Part D covers this.

Press Ctrl+C to stop the server.

## 6. Make it fast

What does the highest limit save? [measure.py](measure.py) asks each app 101 times and shows the
middle time:

```bash
uv run python lessons/lesson_09_inputs/measure.py
```

It takes about 8 seconds. One real run:

| Request | Size | Time |
|---|---|---|
| The smallest request, for comparison | 18 bytes | 9.49 ms |
| Before: no limit | 1,288,896 bytes | 37.78 ms |
| After: the most we allow, 100 books | 993 bytes | 12.80 ms |

**Read this table with care.** The first row does almost no work, and still takes 9.49 ms. That is
the cost of the test tool and of FastAPI's basic work. If we take it away, the real work is about 28 ms before, and
about 3 ms after.

The size matters more. It is about 1,300 times smaller, and every byte must travel to the visitor.

There is still some waste. To take 100 titles, our code first makes a list of all 100,000. That was most
of the 3 ms. A
database can do better. We get there in lesson 44.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A highest limit | Clients must ask several times for a long list | A file export, which needs its own design |
| Values in the query | Everybody can see them: logs, history, screens | Passwords, keys, or private facts |
| Values in the body | You cannot save the request as a simple link | A search that people want to share. Use the query |
| A cookie | Browsers send it by themselves, which attackers can misuse | An API used only by other programs. Lesson 56 explains |

## What changed in the Smart Library

[app/main.py](../../app/main.py) can now search and show one book:

| Request | What it does |
|---|---|
| `GET /books?word=em&limit=5` | Finds books by a word in the title, up to 100 at once |
| `GET /books/2` | Shows one book, or an honest 404 |

The word may have at most 100 letters. `POST /books` is there too, but it uses the next lesson, where we
check new data properly.

## Remember

- Path: which one. Query: narrow it down. Body: new data.
- Put fixed addresses above addresses with a gap.
- Every list needs a highest limit.
- Never put a secret in an address.
- Headers and cookies come from the visitor, so do not trust them.

Now try the [exercises](EXERCISES.md).

## Sources and checks

In `reference/fastapi/docs/en/docs/tutorial/`:

- `path-params.md` (including "Order matters") and `path-params-numeric-validations.md`
- `query-params.md` and `query-params-str-validations.md`
- `body-multiple-params.md`, about `embed`
- `header-params.md` and `cookie-params.md`

All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 9.62,
38.62 and 13.33 ms. [test_lesson.py](test_lesson.py) checks the behaviour. Building the list of all
100,000 titles was measured separately, at 2.62 ms.
