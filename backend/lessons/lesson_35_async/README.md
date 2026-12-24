# Lesson 35: AsyncSession

After this lesson you can use a database in `async def` code, and you can prevent the two mistakes that nearly everybody makes there.

## 1. The problem

In lesson 13, you learned the difference between `def` and `async def`. FastAPI runs a `def` route in a thread, so it may wait. An `async def` route runs on the event loop, together with all others. There, nothing may wait without `await`.

Our `Session` waits **without** `await`. In an `async def` route, one slow question to the database would stop every visitor.

So SQLAlchemy has a second desk for `async def` code: `AsyncSession`. It looks almost the same. But two habits from the normal Session go wrong with it.

## 2. First principles

With a database, there are two kinds of work:

- **Asking the database.** The program sends something, and waits. Here `await` is needed.
- **Working on the desk.** `session.add(book)` or `book.title = "Emma"` changes only things in memory. Nothing waits, so there is no `await`.

Python lets other tasks work **only at an `await`**. So SQLAlchemy must know: "somebody is awaiting me now". If a question to the database starts at a place without `await`, SQLAlchemy cannot wait there. It raises the error `MissingGreenlet`.

A **greenlet** is a small helper from another package. With it, SQLAlchemy can stop in the middle of its normal code and wait. `await session.get(...)` starts such a helper. A plain `book.reviews` does not. Hence the name: the greenlet is missing.

```mermaid
flowchart TD
    A["await session.get(Book, 1)"] --> B["helper is there: SQLAlchemy may wait"]
    C["book.reviews"] --> D["no await, no helper: MissingGreenlet"]
```

**In the library:** you may walk to the archive only if you hang up a sign: "back soon, please help the others". The sign is `await`. Whoever opens an empty folder at the desk, and would now have to walk without a sign, is stopped at the door.

**Where this picture stops being accurate:** no person is walking. One single thread jumps between many tasks.

## 3. Make it work

Two packages are new. `aiosqlite` is the asynchronous **driver** for SQLite. `greenlet` is the helper. Both are already in `pyproject.toml`, so `uv sync` is enough.

From [library.py](library.py):

```python
engine = create_async_engine(f"sqlite+aiosqlite:///{Path(folder) / 'library.db'}")
async with engine.begin() as connection:
    # create_all is a normal function, so we lend it our connection.
    await connection.run_sync(Base.metadata.create_all)
new_session = async_sessionmaker(engine, expire_on_commit=False)
```

- `sqlite+aiosqlite`: the kind of database, a plus sign, and the driver.
- `run_sync` calls a normal function from async code, together with the helper.
- `expire_on_commit=False` matters here. Otherwise every object is old after a commit. The next `book.title` would ask the database, without `await`. This helps only after a **commit**. After a `rollback`, objects are old anyway. Then use `await session.refresh(book)`, or fetch them again.

From [step1_works.py](step1_works.py):

```python
async with new_session() as session:
    book = await session.get(Book, 1)
    print("found:", book.title)

    book.title = "Emma"  # nothing waits here, so there is no await
    session.add(Book(title="Dune"))
    await session.commit()

    question = select(Book.title).order_by(Book.id).limit(2)
    titles = await session.scalars(question)
    print("titles:", titles.all())
```

```bash
uv run python -m lessons.lesson_35_async.step1_works
```

```text
found: Book 1
titles: ['Emma', 'Book 2']
```

These need `await`: `get`, `get_one`, `scalars`, `execute`, `flush`, `commit`, `rollback`, `refresh` and `delete`. This does not: `add`.

`delete` is a surprise. It may first have to fetch the children of the object (lesson 32), so it needs `await` too.

## 4. Make it break

Both mistakes are in [step2_breaks.py](step2_breaks.py).

**Mistake 1: a hidden question.**

```python
book = await session.get_one(Book, book_id)
# The mistake: this touches the database, and nothing says await.
return [review.stars for review in book.reviews]
```

This is the lazy loading of lesson 33. There it was slow. Here it is an error.

**Mistake 2: one session for many tasks.**

```python
async with new_session() as session:  # The mistake: one desk for all tasks.
    tasks = [add_book(session, f"New {n}") for n in range(10)]
    return await asyncio.gather(*tasks, return_exceptions=True)
```

With `return_exceptions=True`, `gather` puts errors into the list of answers, and does not raise them.

```bash
uv run python -m lessons.lesson_35_async.step2_breaks
```

```text
1. a hidden question
   (sqlalchemy.exc.MissingGreenlet) greenlet_spawn has not been called
2. ten tasks add a book, with one session
   tasks with an error: 10
   This transaction is closed
   books saved: 0
```

The first message is the famous one. SQLAlchemy wraps this error in another one, a `StatementError`. So `except MissingGreenlet` does not catch it here. Look for `greenlet_spawn` in the message. It nearly always means: **something asked the database at a place without `await`.**

In the second case, ten tasks put their books on one desk. The first one begins to commit. While it waits, the second one wants to commit the same transaction. All ten fail, and **no book is saved**. The program shows only the first error. The other nine say `Method 'commit()' can't be called here`, because another task is in the middle of it.

We ran this 30 times, and it always ended like this. But do not rely on an error. When ten tasks only **read** with one session, we saw no error at all. The mistake is still there. It only waits for a worse day.

## 5. Make it right

From [step3_better.py](step3_better.py):

**Load in advance.** You know this from lesson 33:

```python
in_advance = [selectinload(Book.reviews)]
book = await session.get_one(Book, book_id, options=in_advance)
return [review.stars for review in book.reviews]
```

**One session per task.** The function gets the *maker* of sessions, not a session. `NewSession` is our short name, in `library.py`, for the type of this maker:

```python
async def add_book(new_session: NewSession, title: str) -> None:
    async with new_session() as session:
        session.add(Book(title=title))
        await session.commit()
```

```bash
uv run python -m lessons.lesson_35_async.step3_better
```

```text
stars: [5, 3] questions: 2
books saved: 10
```

Sometimes you notice only later that you need the reviews. Then ask for them by name, with a visible `await`:

```python
await session.refresh(book, ["reviews"])
```

And `lazy="raise"` from lesson 33 helps here too. Its error names the relationship that you forgot. That is much easier to understand than `greenlet_spawn`.

## 6. Make it fast

Is async faster? We asked the same small question 1,000 times, one after the other:

```bash
uv run python -m lessons.lesson_35_async.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Session | Time for one question |
|---|---|
| `Session` | 1.41 ms |
| `AsyncSession` | 4.41 ms |

**Here, async is about three times slower.** There is more work for each question: the helper, the event loop, and a thread, because `aiosqlite` runs SQLite in a thread of its own.

Async does not make one question faster. It lets one thread look after many visitors **while they wait**. That pays off when there is much waiting: a database on another computer, slow AI services, thousands of open connections. A SQLite file on the same computer gives almost nothing to wait for.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| `Session` in `def` routes | One thread for each waiting request | If thousands of requests wait at the same time |
| `AsyncSession` in `async def` routes | Every hidden question is an error, and each question costs more | If the app has little to wait for |
| `Session` in `async def` routes | It stops everybody | Never do this |

## What changed in the Smart Library

Nothing. The app stays with `Session` and `def` routes, on purpose. They are correct, they are simpler, and here they are also faster. In a later part of the course, the app will wait for AI services. Those routes can be `async def`, while the others stay as they are.

## Remember

- `await` for everything that asks the database. No `await` for work on the desk.
- `greenlet_spawn has not been called` means: a hidden question without `await`.
- Load in advance, set `expire_on_commit=False`, and use `lazy="raise"`.
- One task, one `AsyncSession`. Pass on the maker, not the session.
- Async is for waiting. It does not make one question faster.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/extensions/asyncio.rst`, "Preventing Implicit IO when Using AsyncSession"
- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, "Is the Session thread-safe? Is AsyncSession safe to share in concurrent tasks?"
- `reference/fastapi/docs/en/docs/async.md`, about `def` and `async def` routes
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 1.26 and 4.07 ms.
- [test_lesson.py](test_lesson.py) checks the claims. A warning there, "coroutine 'Connection.cursor' was never awaited", belongs to mistake 1. You do not need to read the tests.
