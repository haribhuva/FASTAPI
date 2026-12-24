# Lesson 39: Two members, one last copy

After this lesson you can make sure that the last copy is lent only once, even if ten members come at the same moment.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

One copy of "Dune" is left. Asha and Ravi press "borrow" in the same second. Both read: "Enjoy your book!" But only one copy is there.

Such a mistake is mean. You try the page, and it works. All your normal tests are green. It appears only on a busy day.

## 2. First principles

Our program does three things:

1. **Look:** how many copies are there?
2. **Decide:** more than 0, so yes.
3. **Write:** one less.

Between looking and writing, there is a small gap. If somebody else comes into this gap, the decision is based on an old number.

```mermaid
sequenceDiagram
    participant A as Asha
    participant D as Database
    participant R as Ravi
    A->>D: how many copies?
    D-->>A: 1
    R->>D: how many copies?
    D-->>R: 1
    A->>D: write 0
    R->>D: write 0
    Note over A,R: two loans, one copy
```

You know this since lesson 20: it is a **race condition**. There, a lock in Python helped. Here it does not. In a real library, several copies of the app are running, and a lock in Python works only inside one of them. **All of them share only the database. So the database must do it.**

There are two attitudes:

- **Pessimistic:** "somebody will surely come in between." You lock the row first, and then you look. The others wait.
- **Optimistic:** "probably nobody will come." You look without a lock. When you write, you check that nothing has changed. If something has, you begin again.

**In the library:** the pessimist takes the book from the shelf, holds it, and then thinks. The optimist writes down the title, thinks at the desk, and then looks if the book is still there.

**Where this picture stops being accurate:** the pessimist does not hide anything. Others may still **read** the row. They only cannot change it.

## 3. Make it work

From [step1_works.py](step1_works.py), the simple way:

```python
book = session.get_one(Book, book_id)
if book.copies == 0:
    return False
book.copies -= 1
session.add(Loan(book_id=book_id, member_id=member_id))
session.commit()
return True
```

```bash
uv run python -m lessons.lesson_39_last_copy.step1_works
```

```text
Asha: True
Ravi: False
copies and loans: (0, 1)
```

One after the other, this is right.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) sends ten members at the same moment. In [library.py](library.py), a `Barrier` helps. It is like a starting line: nobody passes until all ten are there.

```bash
uv run python -m lessons.lesson_39_last_copy.step2_breaks
```

```text
heard yes: 8
copies and loans: (0, 8)
```

One copy, and eight members with a loan. On your computer, the number may be another one. We saw 7 and 8.

Look at the `0`. The rule `CHECK (copies >= 0)` did not help. Everybody wrote a 0, and a 0 is allowed.

## 5. Make it right

All three ways are in [step3_better.py](step3_better.py).

**With a lock (pessimistic):**

```python
book = session.get_one(Book, book_id, with_for_update=True, populate_existing=True)
```

This sends `SELECT ... FOR UPDATE`. The row is locked until the end of the transaction. The next member waits here, and then reads the new number. The rest stays the same.

Do not forget `populate_existing=True` (lesson 29). If the book is on the desk already, the row is locked, but the object keeps its **old number**. Then two members get the last copy again.

**With a check (optimistic):**

```python
change = (
    update(Book)
    .where(Book.id == book_id, Book.copies == copies)
    .values(copies=copies - 1)
)
if session.execute(change).rowcount == 1:
    ...
session.rollback()  # Somebody was quicker. Look again.
```

"Write one less, **if** the number is still the one that I read." If `rowcount` is 0, somebody was quicker. SQLAlchemy can do this check by itself, with a version number in each row. It is called `version_id_col`.

**In one step:**

```python
change = (
    update(Book)
    .where(Book.id == book_id, Book.copies > 0)
    .values(copies=Book.copies - 1)
)
if session.execute(change).rowcount == 0:
    return False
```

Here there is no gap at all. The database looks and writes in one command. If two arrive together, the second one waits a moment. Then PostgreSQL checks the condition **again**, with the new number.

```bash
uv run python -m lessons.lesson_39_last_copy.step3_better
```

```text
with a lock   heard yes: 1, copies and loans: (0, 1)
with a check  heard yes: 1, copies and loans: (0, 1)
in one step   heard yes: 1, copies and loans: (0, 1)
```

## 6. Make it fast

Eight librarians lend 200 copies. First each one has a book of their own. Then all lend the same book.

```bash
uv run python -m lessons.lesson_39_last_copy.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Way | Own books | The same book |
|---|---|---|
| With a lock | 1.25 s | 2.04 s |
| With a check | 1.45 s | **6.70 s** |
| In one step | 1.16 s | **1.82 s** |

With separate books, all three are about the same. With one popular book, the optimist loses a lot of time: most tries fail, and the work was for nothing.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| In one step | The decision must fit into one `WHERE` | Counting up or down. **Try this first** |
| Lock first | Others wait. A slow program blocks them all | If Python must decide something in between |
| Check at the end | Repeated work if many want the same row | If a human edits a page for minutes. You cannot hold a lock that long |

**Never wait for something slow while you hold a lock**, such as a letter or another website. Everybody who wants this row waits with you.

What about `SERIALIZABLE` from the last lesson? It would be right too. But each program that writes must then use it and try again.

SQLite does not know `FOR UPDATE`. SQLAlchemy leaves it out there, without a word. The way "in one step" works with both databases.

## What changed in the Smart Library

In [loans.py](../../app/loans.py):

- `lend` takes the copy in one step. The old weak point is gone.
- `bring_back` had a race too. If the same loan came back twice at the same moment, **both** requests found it, and both added a copy. Now it looks at `rowcount`:

```python
db.execute(one_more)
if db.execute(delete(Loan).where(Loan.id == loan_id)).rowcount == 0:
    raise LoanNotFoundError
db.commit()
```

Only one request can really delete the loan. All others get a 0. They stop **before** the commit, so their extra copy disappears again.

[test_races.py](../../app/test_races.py) sends eight visitors at once. With the old code, the first two tests failed. With the new code, they pass. Run them with PostgreSQL:

```bash
TEST_ON=postgres uv run pytest app/test_races.py
```

Look at `session.connection()` in this file. Without it, each visitor would connect **after** the starting line, and they would arrive one by one. Then the test was sometimes green, although the code was wrong. **A test for a race must be tried with the broken code, and more than once.**

## Remember

- Between looking and writing, there is a gap. Somebody can come in.
- A lock in Python protects one program. The database protects all.
- Best of all, look and write in one command, and read `rowcount`.
- Pessimistic: lock, then look. Optimistic: look, then check.
- A race needs its own test. Normal tests never find it.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html), about `FOR UPDATE`: it stops writers of the same row, and not readers
- [PostgreSQL: Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html), about `UPDATE` on the default level: the condition is checked again
- `reference/sqlalchemy/doc/build/orm/versioning.rst`, about `version_id_col`
- The numbers come from real runs of [measure.py](measure.py).
- [test_lesson.py](test_lesson.py) checks the claims.
