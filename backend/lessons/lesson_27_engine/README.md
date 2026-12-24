# Lesson 27: Engine, connection, pool and transaction

After this lesson you can explain how Python talks to a database, and make sure that a change happens completely or not at all.

## 1. The problem

Lending a book needs two changes: one copy fewer on the shelf, and a new loan in the list. The program makes the first change. Then the power fails.

Now a copy is missing from the shelf, and no loan says who has it. The book is lost, and nobody did anything wrong.

There is a second problem. Each question to the database needs an open line to it. If every request opens a line and forgets to close it, the lines run out one day. Then the whole library stands still.

## 2. First principles

### All or nothing

Some changes belong together. We need a way to say: "these commands are **one** thing". That is a **transaction**. It has a beginning, and one of two ends:

- **Commit:** all of it is final.
- **Rollback:** none of it ever happened.

There is no third end. After a crash, the database chooses the rollback by itself.

### An open line is expensive

A **connection** is an open line to the database. Opening one takes time, above all when the database is a server on another computer. So we do not hang up after each question. We keep some open lines, and lend them out. This collection is the **pool**.

```mermaid
flowchart LR
    R1["Request 1"] --> E["Engine"]
    R2["Request 2"] --> E
    E --> P["Pool<br/>open connections"]
    P --> D[("Database")]
```

| Name | What it is | How many |
|---|---|---|
| **Engine** | Knows the address of the database, and owns the pool | One for the whole app |
| **Pool** | Keeps open connections, and lends them out | One in each engine |
| **Connection** | One open line. One user at a time | A few, used again and again |
| **Transaction** | A group of changes on one connection | Many, and short |

**In the library:** the engine is the front desk. The pool is a shelf with a few phones that are connected to the archive. You borrow a phone, ask your questions, and put it back for the next one.

**Where this picture stops being accurate:** if all phones are out, a person walks away after a while, or shares. A program waits, and then fails with an error.

## 3. Make it work

From now on we use **SQLAlchemy**, the best-known database package for Python. It has been installed since lesson 1. It speaks to SQLite, PostgreSQL and others in almost the same way.

[library.py](library.py) makes the engine:

```python
engine = create_engine(f"sqlite:///{file}", **options)
```

`sqlite:///` followed by a file name is the address of the database. `**options` hands over all further named values. You will see one in the next section.

This does not connect yet. A connection is opened when it is first needed.

(The function `check_references` in the same file switches on SQLite's check of foreign keys, which you know from lesson 26. `@event.listens_for(engine, "connect")` means: call this function for each new connection. It receives the plain SQLite connection of lesson 25, so a plain text is enough there. A connection of SQLAlchemy always needs `text(...)`.)

[step1_works.py](step1_works.py) asks a question, and then makes a change:

```python
with engine.connect() as connection:
    question = text("SELECT id, title FROM books WHERE copies > :least")
    for row in connection.execute(question, {"least": 1}):
        print("found:", row.id, row.title)

with engine.begin() as connection:
    command = text("UPDATE books SET copies = copies + 1 WHERE id = :id")
    connection.execute(command, {"id": 1})
```

- `text(...)` says: this is SQL that I wrote myself.
- `:least` is a place for a value, like `?`. It has a name, and the values come in a dictionary. The value is **never** glued into the SQL.
- `row.id` reads one column of a row. For an answer with exactly one row and one column, the lesson uses `scalar_one()`. It gives you just that value.
- `engine.connect()` borrows a connection. At the end of `with`, it goes back to the pool. **Changes that you did not commit are taken back.**
- `engine.begin()` does the same, but it **commits** at the end. If an error happens inside, it takes everything back.

So: `connect()` for looking, and `begin()` for changing.

At the end of the program, `engine.dispose()` closes the open connections in the pool.

The file sets `engine.echo = True`. Then SQLAlchemy shows every command:

```bash
uv run python -m lessons.lesson_27_engine.step1_works
```

```text
BEGIN (implicit)
SELECT id, title FROM books WHERE copies > ?
[generated in 0.00080s] (1,)
found: 2 Emma
ROLLBACK
BEGIN (implicit)
UPDATE books SET copies = copies + 1 WHERE id = ?
[generated in 0.00040s] (1,)
COMMIT
```

(We left out the date and the name at the beginning of each line.)

SQLAlchemy has turned `:least` into SQLite's `?`. The value `(1,)` is sent separately. `generated in` is the time for preparing the SQL.

`BEGIN` starts a transaction. "Implicit" means: SQLAlchemy counts this as the start, but sends nothing. Python's driver for SQLite (the package that does the talking) sends the real `BEGIN` just before the first change. The first part ends with `ROLLBACK`. That is no error: nothing was changed, so there is nothing to keep.

Remember `echo`. It is the best way to see what really happens.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) lends a book in two separate transactions:

```python
with engine.connect() as connection:
    connection.execute(TAKE_COPY, {"id": book_id})
    connection.commit()  # The mistake: the work is only half done.
    if member == "Ravi":
        raise RuntimeError("the program stops here")
    connection.execute(WRITE_LOAN, {"id": book_id, "member": member})
    connection.commit()
```

Its second part borrows connections, and never gives them back.

```bash
uv run python -m lessons.lesson_27_engine.step2_breaks
```

```text
1. a crash between two commits
   the program stops here
   copies of Dune: 0
   loans: 0
2. connections that never come back
   questions answered: 15
   question 16 waited 2.0 s
   QueuePool limit of size 5 overflow 10 reached, connection timed out, timeout 2.00
```

1. **Half a loan.** The only copy of Dune is gone, and there is no loan.
2. **An empty pool.** By default, SQLAlchemy keeps up to 5 connections, and opens up to 10 more when it is busy. That makes 15. Question 16 waited, and then failed.

We set the waiting time to 2 seconds, with `pool_timeout=2`. The default is **30 seconds**. So in a real app, visitors look at an empty page for half a minute, and then get an error. Remember this message. You will meet it one day.

## 5. Make it right

From [step3_better.py](step3_better.py):

```python
def lend(engine: Engine, book_id: int, member: str) -> None:
    with engine.begin() as connection:
        taken = connection.execute(TAKE_COPY, {"id": book_id})
        if taken.rowcount == 0:
            raise NoCopyLeftError
        if member == "Ravi":
            raise RuntimeError("the program stops here")
        connection.execute(WRITE_LOAN, {"id": book_id, "member": member})
```

- Both changes stand in **one** `begin()` block. There is one commit, at the very end.
- If anything goes wrong inside, both are taken back.
- `TAKE_COPY` has a condition: `... WHERE id = :id AND copies > 0`. If no copy is left, it changes 0 rows, and we stop with an error of our own.

```bash
uv run python -m lessons.lesson_27_engine.step3_better
```

```text
Ravi has no book: RuntimeError('the program stops here')
   copies: 1, loans: 0
Asha has the book
   copies: 0, loans: 1
Mina has no book: NoCopyLeftError()
   copies: 0, loans: 1
1,000 questions, open connections: 1
```

After Ravi's crash, the copy is back on the shelf. In every state, copies and loans together make one.

The last line shows the pool. A thousand questions, one after another, needed only **one** open connection. It came back after each question, because of `with`.

**Why it works:** the first `UPDATE` is only a proposal until the commit. The database keeps what it needs to undo it. And `with` gives the connection back in every case, even after an error.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_27_engine.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Work | Time |
|---|---|
| One question, new connection each time | 1.255 ms |
| One question, connection from the pool | 0.417 ms |
| 200 loans, each with its own commit | 2,411.8 ms |
| 200 loans, one commit | 29.5 ms |

(For the first row, `NullPool` is a pool that keeps nothing. So each question opens a new connection.)

The pool makes a small question 3 times faster. SQLite is only a file, so opening it is cheap. A database server must also check a password over the network, so there the difference is usually larger. We will measure that in lesson 36.

The second pair matters more. Each commit waits until the disk has stored the change, about 12 ms here. **One commit for 200 loans was about 80 times faster.**

But do not put things together only for speed. If loan 199 fails, all 200 are taken back. So first ask: **what belongs together?**

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| One long transaction | It holds a connection. While it writes, others may have to wait | Never while you wait for something slow, such as an email or a visitor |
| A larger pool | Each open connection uses memory in the database | When the real problem is a connection that nobody gives back |
| `begin()` | It commits only at the end | When you must commit in the middle. Often, two `begin()` blocks are clearer |

**Keep transactions short.** Prepare everything first. Then begin, change, commit. Send the letter afterwards.

And remember: a rollback takes back **changes in the database**. It cannot take back an email.

## What changed in the Smart Library

Nothing yet. In lesson 31, the app gets one engine, and each request borrows a connection from its pool.

## Remember

- One engine for the whole app. It owns the pool.
- Borrow connections with `with`, always.
- What belongs together goes into one transaction.
- "QueuePool limit reached" usually means: somebody does not give connections back, or keeps them too long.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/tutorial/dbapi_transactions.rst`, about `connect`, `begin` and `text`
- `reference/sqlalchemy/doc/build/core/pooling.rst`, about the pool and its size
- `reference/sqlalchemy/lib/sqlalchemy/dialects/sqlite/base.py`, about foreign keys. It shows a longer version of our `check_references`, which also works with other settings of the connection.
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 1.277, 0.428, 2,434.9 and 29.7 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
