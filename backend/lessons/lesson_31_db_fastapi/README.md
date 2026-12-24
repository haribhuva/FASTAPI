# Lesson 31: A database inside FastAPI

After this lesson your API keeps its books when it stops, and each request works with a Session of its own.

## 1. The problem

Our API forgets everything when it stops. That was fine for learning. Now real members come.

We have both parts: a web app, and a database. But how do we put them together? Who opens the Session, and who closes it? And what does a visitor see if saving fails?

The worst mistake here is a polite lie: the visitor reads "your book is on the shelf", and it is not.

## 2. First principles

Three things live for different lengths of time:

| Thing | It lives | How many |
|---|---|---|
| The engine, with its pool | As long as the app | One |
| The `sessionmaker` | As long as the app | One |
| A Session | As long as **one request** | One for each request |

Why one Session for each request? You know the reasons from lessons 28 to 30:

- A request is **one job**. It succeeds as a whole, or not at all.
- An empty desk means fresh values.
- An error of one visitor must not disturb the next one.
- A Session is not made for several threads at once.

And you know the tools for it: dependencies with `yield` (lesson 16) and `scope="lifespan"` (lesson 18).

```mermaid
sequenceDiagram
    participant V as Visitor
    participant A as FastAPI
    participant S as Session
    participant D as Database
    Note over A,D: The app starts: one engine
    V->>A: POST /books
    A->>S: open a new Session
    S->>D: INSERT
    S->>D: COMMIT
    A-->>V: 201
    A->>S: close it
```

**In the library:** each visitor gets a clean desk. At the end, it is cleared for the next one.

**Where this picture stops being accurate:** a desk in a library is there all the time. A Session is made new each time, because that costs almost nothing.

## 3. Make it work

From [step1_works.py](step1_works.py). First the part that lives as long as the app:

```python
def open_database() -> Iterator[sessionmaker[Session]]:
    """Runs once, when the app starts, and tidies up when it stops."""
    FILE.parent.mkdir(exist_ok=True)
    engine = create_engine(f"sqlite:///{FILE}")
    Base.metadata.create_all(engine)
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


NewSession = Annotated[sessionmaker[Session], Depends(open_database, scope="lifespan")]
```

`create_all` makes the tables that are missing. `expire_on_commit=False` keeps the objects readable after the commit, because the answer is built from them (lesson 30).

Then the part for one request:

```python
def get_session(new_session: NewSession) -> Iterator[Session]:
    """Give each request a desk of its own."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]
```

A route names `db: Db`, and gets its Session:

```python
@app.post("/books", status_code=201, response_model=PublicBook)
def add_book(new_book: NewBook, db: Db) -> Book:
    book = Book(**new_book.model_dump())
    db.add(book)
    db.commit()
    return book
```

There are now **two kinds of models** in [models.py](models.py), in three classes. Each has its own work:

- `NewBook` (Pydantic) checks what comes in.
- `Book` (SQLAlchemy) is saved in the table.
- `PublicBook` (Pydantic) chooses what goes out. `ConfigDict(from_attributes=True)` allows Pydantic to read the values from an object, and not only from a dictionary.

The title is written as `title: Mapped[str] = mapped_column(unique=True)`. That is the `UNIQUE` rule of lesson 25. In `list_books`, `.limit(100)` asks for at most 100 rows.

`**new_book.model_dump()` hands over all fields as named values.

The routes are `def`, and not `async def`. The Session **waits** for the database and blocks its thread (lesson 19). In lesson 35, we use an asynchronous Session.

```bash
uv run uvicorn lessons.lesson_31_db_fastapi.step1_works:app
```

Open http://127.0.0.1:8000/docs, and add a book with `POST /books`:

```json
{"title": "Emma", "copies": 2}
```

Now stop the server with Ctrl+C, start it again, and ask `GET /books`. **Emma is still there.** The file is `practice/lesson_31.db`.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) makes two mistakes:

```bash
uv run python -m lessons.lesson_31_db_fastapi.step2_breaks
```

```text
1. a commit after the answer, for the same title twice
   answers: [201, 201]
   on the shelf: ['Emma']
2. one session for 200 visitors, 8 at a time
   answers: {201: 3, 500: 197}
   on the shelf: 3
```

(In the second part, the numbers differ a little in each run. SQLAlchemy may also print a warning there. It is right.)

**1. The polite lie.** To save typing, somebody put the commit into the dependency:

```python
def commit_at_the_end() -> Iterator[Session]:
    with new_session() as session:
        yield session
        session.commit()  # The mistake: the answer has already left.
```

A title must be unique in this table, so the second Emma is refused. But what stands after `yield` runs **after the answer was sent** (lesson 16). So the visitor reads "201, on the shelf", and the book is not there. Only our own log knows about it.

**2. One desk for everybody.** All visitors share one Session. They write on it at the same time, and only 3 of 200 books were saved.

Step 1 has a problem too. Add the same title twice there: you get a 500. The visitor thinks that our server is broken, but the title was simply taken.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
@app.post("/books", status_code=201, response_model=PublicBook)
def add_book(new_book: NewBook, db: Db) -> Book:
    book = Book(**new_book.model_dump())
    db.add(book)
    try:
        db.commit()
    except IntegrityError as error:
        raise HTTPException(409, "This title is on the shelf already") from error
    return book
```

- **The commit stands in the route**, before the `return`. If it fails, no promise has been made.
- `IntegrityError` comes from `sqlalchemy.exc`. It means that a rule of the table said no. We turn it into **409**, "this does not fit with what is there".
- After the error, `with new_session()` closes the Session, and that takes back everything unfinished.

**Why do we not ask first whether the title is free?** Two visitors could ask at the same moment, and both would hear "yes". The `UNIQUE` rule of the table decides for certain.

Here we know that only one rule can say no. If a table has several rules, do not guess. Check the other ones first.

One more trap: a visitor asks for book 99999999999999999999. SQLite cannot hold this number, and step 1 answers 500. So step 3 sets a limit at the door: `Path(ge=1, le=LARGEST_ID)`. `LARGEST_ID` is 2,147,483,647, the largest number that a normal whole-number column of PostgreSQL can hold. We will move there in lesson 36. Numbers in the body need a limit too. That is why
`copies` in `NewBook` has `le=1_000`.

**Try it:** stop the old server, and start `step3_better:app` in the same way. Add Emma again. Now the answer is a 409, with a clear reason.

### Another way

You will also see `Depends(get_session, scope="function")` with a commit after the `yield`. Then the commit runs before the answer is sent, and a failure becomes an error. But the answer is **built** before the commit, so a new book has no number yet. You would need a
`flush()` in the route. We prefer the commit in the route. There, everybody can see it.

### Testing with a database of its own

Tests must never touch the real books. `open_database` is a dependency, so a test can replace it:

```python
engine = create_engine(f"sqlite:///{tmp_path}/library.db")
Base.metadata.create_all(engine)
new_session = sessionmaker(engine, expire_on_commit=False)
app.dependency_overrides[open_database] = lambda: new_session
with TestClient(app) as client:
    ...
```

`lambda: new_session` is a tiny function without a name, which returns `new_session`. Set the override **before** the `with`, because the lifespan starts there.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_31_db_fastapi.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Work | Time |
|---|---|
| Read from a dictionary | 0.0005 ms |
| Open and close a Session | 0.0358 ms |
| Open a Session, read one book | 1.2615 ms |
| The same, with a **new engine** each time | 5.8575 ms |
| Open a Session, add one book | 14.2644 ms |

1. A Session for each request costs almost nothing. So there is no reason to share one.
2. A new engine for each request makes reading more than four times slower. It has a new pool, and prepares everything again. Keep one engine.
3. Memory is much faster than a database. That is the price for keeping the books safe.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Commit in the route | You can forget it. Then nothing is saved, and there may be no error | For routes that only read |
| `create_all` at the start | It makes missing tables, but **never changes** an existing one | As soon as the data matters. Lesson 37 brings migrations |
| `def` routes with a normal Session | Each waiting request needs a thread | For very many slow questions at once (lesson 35) |
| SQLite | Only one writer at a time | For many visitors who write (lesson 36) |

**Test that a change is still there** in a second request. That finds a forgotten commit.

## What changed in the Smart Library

A great deal. **The books and members now live in a database.** The dictionaries and the locks are gone.

| File | What is new |
|---|---|
| [database.py](../../app/database.py) | The engine, and the Session for each request |
| [models.py](../../app/models.py) | The tables `books` and `members` |
| [books.py](../../app/books.py), [members.py](../../app/members.py) | They ask the database |
| [add_examples.py](../../app/add_examples.py) | Puts three books on empty shelves |
| [conftest.py](../../app/conftest.py) | Gives each test a database of its own |

```bash
uv run python -m app.add_examples
uv run uvicorn app.main:app --reload
```

- The new setting `LIBRARY_DATABASE_URL` says where the books are kept. By default, it is the file `library.db` in `backend`. Git ignores it.
- `String(200)` in the tables names the longest text. SQLite does not check it, but PostgreSQL does.
- `setattr(book, "title", "Emma")` in `books.py` does the same as `book.title = "Emma"`. We need it there, because the name stands in a variable.
- Two members cannot have exactly the same email address any more. (Capital letters still count as different.) The second one gets a 409 with the code `email_taken`.
- The search now happens in the database. `icontains` ignores capital letters. With SQLite, that works only for the letters a to z, and not for letters such as É.
- `autoescape=True` matters: in SQL's search, `%` means "anything". Without it, a visitor who searches for `%` would find every book.

## Remember

- One engine for the app. One Session for each request.
- Commit **before** you answer.
- An `IntegrityError` is often the visitor's problem: 409, and not 500.
- Each test gets its own database.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/tutorial/dependencies/dependencies-with-yield.md`, about `yield`, `scope` and the moment of the answer
- `reference/fastapi/docs/en/docs/advanced/testing-lifespan.md`, about the override before `with`
- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, about the life of a Session
- FastAPI's own page about databases uses SQLModel, a package on top of SQLAlchemy. We use SQLAlchemy directly, so that you see every part.
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 0.0005, 0.0359, 1.3252, 6.0723 and 13.7597 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
