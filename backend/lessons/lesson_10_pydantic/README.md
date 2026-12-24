# Lesson 10: Pydantic validation

After this lesson you can stop bad data at the front desk, before it reaches your shelves.

## 1. The problem

A tired librarian adds a book. They type `-412` pages, and they write `copys` instead of `copies`.
Nobody notices.

Next month, a report says that the average book has minus 40 pages. Where did the error come from? There
are now thousands of books. Finding the bad one is slow, and by then other records depend on it.

**Bad data is cheapest to stop at the door.** But checking every value by hand means many `if` lines for
each address, and it is easy to forget one.

## 2. First principles

Good data must pass three questions:

1. **Shape:** are all the parts there, and is each one the right kind? Pages must be a number.
2. **Sense:** is the value possible? A book cannot have -412 pages.
3. **Surprises:** is there anything we did not ask for? `copys` is probably a mistake.

Checking data like this is called **validation**.

Instead of writing steps, we can write a **description** of good data. Then a tool compares each new book
with the description. **Pydantic** is that tool, and FastAPI uses it. A description is a class called a
**model**. One value inside it, such as `title`, is a **field**.

```mermaid
flowchart LR
    A["JSON from the visitor"] --> B{"Does it match<br/>the model?"}
    B -- "yes" --> C["Your function<br/>gets a checked book"]
    B -- "no" --> D["422, with a list<br/>of every problem"]
```

**In the library:** the model is a form with rules printed on it. The front desk checks the form before
anyone carries it inside.

**Where this picture stops being accurate:** Pydantic knows only the rules you write. A clerk might notice
that *Dune* was not written by Jane Austen. Pydantic will not.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
class NewBook(BaseModel):
    title: str
    author: str
    pages: int
    copies: int = 1


@app.post("/books", status_code=201)
def add_book(book: NewBook) -> NewBook:
    BOOKS.append(book)
    return book
```

- `BaseModel` in brackets means "start from Pydantic's class, and add to it". You saw brackets like this
  in lesson 6. As with `@dataclass`, Pydantic reads the lines below as instructions, and gives each book its
  own values.
- `copies` has a default value, so the visitor may leave it out. The other three must be sent.
- The parameter `book` has a model as its type hint. That tells FastAPI to read the **body**.

You can also make a model yourself, by giving the values by name:
`NewBook(title="Dune", author="Frank Herbert", pages=412)`. If they break a rule, Pydantic raises a
**`ValidationError`**, which lists the problems. FastAPI turns it into the 422 that a visitor sees.

Start it, and use `POST /books` from http://127.0.0.1:8000/docs:

```bash
uv run uvicorn lessons.lesson_10_pydantic.step1_works:app --reload
```

Send a good book:

```json
{"title": "Dune", "author": "Frank Herbert", "pages": 412}
```

You get 201, and `copies` was filled in:

```json
{"title": "Dune", "author": "Frank Herbert", "pages": 412, "copies": 1}
```

Now send a bad one: `{"title": "Dune", "pages": "many"}`. You get 422. Shortened, it says:

```json
{"detail": [
  {"type": "missing", "loc": ["body", "author"], "msg": "Field required"},
  {"type": "int_parsing", "loc": ["body", "pages"],
   "msg": "Input should be a valid integer, unable to parse string as an integer"}
]}
```

It reports **both** problems at once, and says where each one is. The visitor can repair everything in one
go.

One surprise: `"pages": "412"`, as text, **is accepted**, and becomes the number 412. Pydantic changes
some values like this. It cannot do it for `"many"`, and it does not turn a number into text.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) uses the same model, and one more address, `GET /books/average-pages`. We checked the
shape. Is that enough?

```bash
uv run uvicorn lessons.lesson_10_pydantic.step2_breaks:app --reload
```

| We send | Status | What is saved |
|---|---|---|
| An empty title, a space as author, -412 pages, 0 copies | **201** | Exactly that nonsense |
| *Emma*, with `"copys": 5` | **201** | `"copies": 1`. The 5 is **lost** |
| A title with 1,000,000 letters | **201** | All 1,000,000 letters |

Try the first two yourself. Send this, and then visit http://127.0.0.1:8000/books/average-pages. The average
is -412:

```json
{"title": "", "author": " ", "pages": -412, "copies": 0}
```

Then send this, and read the answer carefully:

```json
{"title": "Emma", "author": "Jane Austen", "pages": 474, "copys": 5}
```

(We tested the third row with a program. And visit the average only after you add a book. With no books, the
program divides by zero and crashes.)

Every answer says "Created". The second row is the most dangerous. The librarian believes there are five
copies. The library believes there is one. Nobody was told.

The shape was right each time. The **sense** was not.

Press Ctrl+C to stop the server.

## 5. Make it right

[step3_better.py](step3_better.py) adds rules to the description, and a new field, `isbn`, which must be sent:

```python
class NewBook(BaseModel):
    """What a librarian must send to add a book."""

    # A misspelled field is refused, so that it cannot be lost quietly.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(ge=1, le=20_000)]
    copies: Annotated[int, Field(ge=1, le=1_000)] = 1
    isbn: str
```

- `Field(...)` holds the rules for one field. You know `ge` and `le` from lesson 9. `20_000` is 20,000.
- `min_length` and `max_length` limit the number of characters: letters, digits, spaces and marks.
- `model_config` holds rules for the whole model. `extra="forbid"` refuses unknown fields.
- `str_strip_whitespace=True` removes spaces from both ends of text. So `"   "` becomes empty, and
  `min_length=1` refuses it.

### A rule of your own

Some rules are special. An ISBN ends with a **control digit**. It is worked out from the other twelve, so
that most typing mistakes can be noticed. We write that rule as a function:

```python
@field_validator("isbn")
@classmethod
def check_isbn(cls, value: str) -> str:
    digits = value.replace("-", "").replace(" ", "")
    if len(digits) != 13 or not (digits.isascii() and digits.isdigit()):
        raise ValueError("an ISBN must have 13 digits")
    # The sum that checks the control digit is in the full file.
    return digits
```

The function goes inside the class, below the fields.

- `@field_validator("isbn")` means "run this for the field `isbn`". It is imported from `pydantic`.
- `@classmethod` and `cls` are needed here. The book does not exist yet, so there is no `self`. Copy this
  shape.
- `.replace("-", "")` removes every `-`.
- `isdigit()` asks "are these all digits?" Other writing systems have digits too, so `isascii()` also asks
  for plain ones.
- `!=` means "is not equal to". `or` needs one side to be true, and `and` needs both. So the `if` line says:
  "if there are not 13 of them, or if they are not all plain digits".
- Raise a `ValueError` to refuse the value. Pydantic turns it into part of the 422 answer.
- **Return** the value to keep. If you forget, the field becomes `None`. There is **no error**, and
  FastAPI does not catch it here either.

The full file has the sum. You do not need to learn it.

```bash
uv run uvicorn lessons.lesson_10_pydantic.step3_better:app --reload
```

Send this, and then change one thing at a time:

```json
{"title": " Dune ", "author": "Frank Herbert", "pages": 412, "isbn": "978-0-441-17271-9"}
```

| We send | Status | Message |
|---|---|---|
| The book above | 201 | Saved as `Dune`, with the ISBN `9780441172719` |
| The ISBN ends with 8 instead of 9 | 422 | `Value error, this ISBN has a typing mistake` |
| `"pages": -412` | 422 | `Input should be greater than or equal to 1` |
| `"copys": 5` | 422 | `Extra inputs are not permitted` |
| `"title": "   "` | 422 | `String should have at least 1 character` |

**Why this works:** `add_book` runs only after every rule has passed. Nothing that breaks **these rules** can
reach `BOOKS`.

Press Ctrl+C to stop the server.

## 6. Make it fast

Checking takes time. How much? [measure.py](measure.py) reads 20,000 books from JSON in three ways:

```bash
uv run python lessons/lesson_10_pydantic/measure.py
```

It takes about 10 seconds. One real run:

| Way | All 20,000 books | One book |
|---|---|---|
| Read, with no checks | 78.0 ms | 3.90 microseconds |
| Before: read, then check each book | 450.9 ms | 22.54 microseconds |
| After: read and check together | 320.2 ms | 16.01 microseconds |

For **one** book, checking adds about 19 microseconds (22.54 minus 3.90). No visitor will ever notice it.

For thousands of books at once, giving the whole text to Pydantic saved about 30% here. The tool for that is
`TypeAdapter(list[NewBook])`, with `.validate_json(text)`. Use it when you read
large files yourself. FastAPI reads and checks request bodies for you in two steps, like the "Before" row. For
normal requests, that is fast enough.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Strict rules | A real but unusual case may be refused | When you are not sure. Limits should stop nonsense, not surprise honest people |
| Refusing unknown fields | Older clients break if you remove a field | When you receive data from a system that often adds new fields |
| Changing `"412"` to 412 | A client's mistake is hidden | Where an exact type matters. Pydantic has a strict mode |
| Your own validators | More code to test | When `Field` can already say the rule |

**Validation is not the whole of security.** A perfectly shaped request can still come from somebody who has
no right to send it. Part D covers that.

## What changed in the Smart Library

[app/main.py](../../app/main.py) now has `POST /books`, with checked input. It has two models:

- `NewBook` is what the librarian sends.
- `Book(NewBook)` keeps all the same fields **and rules**, and adds an `id`. The **library** chooses the number, so a visitor who sends an
  `id` is refused.

Start it with `uv run uvicorn app.main:app --reload`, and send this from `/docs`. It has no ISBN, because the
Smart Library does not store one yet:

```json
{"title": "Persuasion", "author": "Jane Austen", "pages": 249}
```

Two lines in `add_book` need a note:

- `max(BOOKS, default=0) + 1` is the highest number so far, plus 1. With no books, it starts from 0.
- `new_book.model_dump()` turns a model into a dictionary. In a call, `**` hands over each pair by name. So
  `Book(id=book_id, **new_book.model_dump())` means `Book(id=4, title="Persuasion", author="Jane Austen", ...)`.

The books are still lost when the server stops. Part C repairs that.

## Remember

- Describe good data once. Pydantic checks it every time.
- Check the shape, the sense, and the surprises.
- Refuse unknown fields, or mistakes disappear quietly.
- A validator must return the value.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/body.md` and `body-fields.md`
- `reference/fastapi/docs/en/docs/tutorial/extra-models.md`, about `model_dump()`
- `reference/fastapi/fastapi/routing.py`, which reads a JSON body first and checks it afterwards
- Pydantic is not in our `reference/` folder. We checked its behaviour by running the installed version,
  2.14.4.
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 76.9, 442.4 and
  323.0 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
