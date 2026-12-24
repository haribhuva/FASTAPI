# Lesson 29: Identity map, object states and unit of work

After this lesson you can say what a Session remembers, and you will not be surprised by an old value or a lost change.

## 1. The problem

Asha's screen shows "Emma: 2 copies". In the meantime, Ravi takes both of them. Asha's program asks the database again. The database answers "0". And the program still shows **2**.

Another day, you change an object. There is no error. But nothing is saved.

Neither is a mistake in SQLAlchemy. The Session follows clear rules, and you need to know them.

## 2. First principles

In lesson 28, we called the Session a desk. This desk has three rules.

**Rule 1: one row, one object.** On one desk, there is only one card for book 1. Whoever asks for book 1 gets the **same** card. Otherwise, two cards could say different things. The list of cards on the desk is called the **identity map**.

**Rule 2: every object is in one state.** It is either on the desk or not, and either in the database or not:

| State | On the desk | In the database | How it gets there |
|---|---|---|---|
| **transient** | no | no | `Book(...)`: just made |
| **pending** | yes | not yet | `session.add(book)` |
| **persistent** | yes | yes | Saved, or read from the table |
| **detached** | no | yes | The Session was closed |

(There is a fifth one, **deleted**, for the short time between deleting a row and the commit.)

```mermaid
stateDiagram-v2
    [*] --> transient: Book(...)
    transient --> pending: add
    pending --> persistent: commit
    [*] --> persistent: get or select
    persistent --> detached: close
```

**Rule 3: changes are collected.** The Session notes which cards you have changed. It does not run to the archive after each stroke of the pen. Later, it writes everything in as few commands as it can, and in the right order. This is called the **unit of work**.

**Where the picture of the desk stops being accurate:** the Session does not hold your cards tightly. If no variable of your program uses an unchanged object any more, it may disappear from the desk, and is read again next time.

## 3. Make it work

The tables are those of lesson 28. [library.py](library.py) has two helpers: `state(book)` names the state of an object, and `listen(engine)` writes down each SQL command. You do not need to read it.

From [step1_works.py](step1_works.py):

```python
with Session(engine) as session:
    first = session.get(Book, 1)
    second = session.get(Book, 1)
    print("   the same object:", first is second)
    print("   questions sent:", len(commands))
```

`is` asks whether two names mean the very same object, and not only equal values.

```bash
uv run python -m lessons.lesson_29_identity.step1_works
```

```text
1. the same row is the same object
   the same object: True
   questions sent: 1
2. the life of an object
   just made:     transient
   after add:     pending
   after commit:  persistent
   after closing: detached
3. many changes, few commands
   touched objects: 2
   SELECT books.id, books.title, books.author, books.copies FRO
   SELECT books.id, books.title, books.author, books.copies FRO
   UPDATE books SET author=?, copies=? WHERE books.id = ?
```

1. The second `get` found the book on the desk. It did not ask the database at all.
2. One object goes through four states.
3. We changed the copies of Dune twice, and its author once. That became **one** `UPDATE`, with only the changed columns. We also "changed" the copies of Emma from 2 to 2. `session.dirty` lists Emma as touched, but there is nothing to write.

## 4. Make it break

```bash
uv run python -m lessons.lesson_29_identity.step2_breaks
```

```text
1. an old copy on the desk
   Asha sees copies: 2
   questions sent again: 1
   Asha still sees: 2
   in the table: 0
2. a change after the session is closed
   state: detached
   saved copies: 1
```

**1. The old copy.** Look closely at what [step2_breaks.py](step2_breaks.py) does:

```python
emma = asha.scalars(question).one()
print("   questions sent again:", len(commands))
print("   Asha still sees:", emma.copies)
```

The program **did** ask the database, and the answer was 0. But Emma was already on Asha's desk. Rule 1 says: only one card. So the Session gave back the old card, **without changing it**.

This lasts until the next `commit()` or `rollback()` of Asha's Session. After that, the Session reads each object again when you next use it. Lesson 30 explains this.

Why does it not take the new values? Perhaps you have changed that card yourself. Then the Session would overwrite your work.

**2. The lost change.** The Session was closed. After that, `dune.copies = 99` changes only an object in Python's memory. No Session is watching it. There is **no error**, and nothing is saved.

(Reading a detached object can fail, though. If you commit, close, and then read `book.title`, you get a `DetachedInstanceError`. The object wants to read its row again, but it has no Session. This too is a topic of lesson 30.)

## 5. Make it right

From [step3_better.py](step3_better.py).

**If you need the newest value, ask for it clearly:**

```python
asha.refresh(emma)
```

`refresh` reads the row again, and puts the new values into the object. For many objects at once, tell the question itself:

```python
question = select(Book).order_by(Book.id)
again = question.execution_options(populate_existing=True)
```

`populate_existing=True` means: also fill the objects that are already on the desk. **Careful:** `refresh` throws away your own unsaved changes of this object. So read first, and change afterwards.

**Change things only on the desk.** Do not carry an object from one Session to the next. Carry its **number**:

```python
def set_copies(new_session: sessionmaker[Session], book_id: int, copies: int) -> bool:
    """Take the number and the new value, not an old object from somewhere else."""
    with new_session.begin() as session:
        book = session.get(Book, book_id)
        if book is None:
            return False
        book.copies = copies
        return True
```

```bash
uv run python -m lessons.lesson_29_identity.step3_better
```

```text
old copy: 2
after refresh: 0
all books again: [1, 7]
changed: True
saved copies: 99
```

**Why it works:** each job begins with an empty desk, so it reads fresh values. And each change happens while a Session is watching.

In a web app, this comes almost by itself. One request has one short Session (lesson 31). The old copy is dangerous mainly in programs that run for a long time with one Session, such as a worker.

**Careful:** fresh is not the same as safe. Between your reading and your saving, somebody else can still change the row. Lesson 39 solves that.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_29_identity.measure
```

We asked 1,000 times for the same book, in one Session, on our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Way | Questions to the database | Time |
|---|---|---|
| `session.get(Book, 1)` | 1 | 12.7 ms |
| `select(Book).where(Book.id == 1)` | 1,000 | 994.2 ms |

`get` looks on the desk first. A `select` always asks the database, because only the database knows which rows fit a condition.

So if you know the primary key, use `get`. **But do not use the Session as a memory for your whole app.** Its copies get old, as you have just seen. Lesson 72 builds a real cache.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Trust the desk | The value may be old | When you decide something important with it |
| `refresh` | One more question. Your unsaved changes are lost | For every object, just to be sure |
| A long transaction in one Session | Old values, and other visitors may have to wait | In a web app |
| Passing numbers, not objects | One more `get` | Inside one job. There, pass the object |

## What changed in the Smart Library

Nothing yet. But we have a rule for lesson 31: a function gets the Session of its request, and the number of a book.

## Remember

- On one desk, one row is one object.
- transient, pending, persistent, detached. Only objects on the desk are saved.
- Until the next commit or rollback, a `select` does not overwrite what is already on the desk.
- The Session collects changes, and writes them together.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/session_state_management.rst`, about the states, `refresh` and `populate_existing`
- `reference/sqlalchemy/doc/build/orm/session_basics.rst`, about the identity map and the unit of work
- The numbers came from real runs. A second run of [measure.py](measure.py) gave 12.7 and 1,014.7 ms.
- [test_lesson.py](test_lesson.py) checks the claims. You do not need to read it.
