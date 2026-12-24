# Lesson 45: Bulk operations and large results

After this lesson you can bring hundreds of thousands of rows into the database, and read them again, with little memory.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker. The memory measurement needs Linux or a Mac. On Windows, use WSL (Linux inside Windows).

## 1. The problem

A school sends a file with 200,000 visits to its reading rooms. Your program adds them one by one, and it needs between half an hour and an hour.

Then somebody asks: "how many visits had room 7?" Your program loads all visits, and counts. On your computer, that works. On the small server, the program suddenly disappears. There is no error in your log. The system has **killed** it, because it wanted too much memory.

## 2. First principles

Two costs come back again and again:

1. **Each trip to the database costs time.** Go once with 5,000 rows, and not 5,000 times with one. The dearest trip is the commit, because the disk must confirm it.
2. **What you hold needs space.** A Python object is much larger than the row in the table. 200,000 of them need hundreds of megabytes. But for counting, you need only **one at a time**.

And before both, there is a third question: **must the rows travel at all?** The database can count too.

**In the library:** you do not carry the 200,000 cards to your desk to count them. You ask the archivist for the number. If you really have to see each card, you take one box after the other, and bring each box back.

**Where this picture stops being accurate:** nothing is brought back. Python simply forgets the old objects, and the table never lost its rows.

## 3. Make it work

From [step1_works.py](step1_works.py), as you know it:

```python
session.add_all([Visit(**facts) for facts in new_visits(1_000)])
session.commit()
visits = session.scalars(select(Visit)).all()
```

```bash
uv run python -m lessons.lesson_45_large_data.step1_works
```

```text
visits: 1000
```

For 1,000 rows, this is perfectly fine.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) does the same with 200,000 visits: `.all()`, and then count.

```bash
uv run python -m lessons.lesson_45_large_data.step2_breaks
```

```text
room 7: 6667 visits, 262 MB of memory
```

The answer is right. But this one question needed 262 MB. If four visitors ask at the same time, a server with 1 GB is full.

## 5. Make it right

All of these are in [step3_better.py](step3_better.py).

### Reading: one box after the other

```python
question = select(Visit).execution_options(yield_per=1_000)
with Session(engine) as session:
    return sum(visit.room == "Room 7" for visit in session.scalars(question))
```

`yield_per=1_000` fetches 1,000 rows, gives them to you one by one, forgets them, and fetches the next. It is still **one** question. (`sum` counts here, because `True` counts as 1, and `False` as 0.)

Three traps:

- Do not write `.all()` behind it. That would collect everything again.
- It cannot forget objects that you changed, or that you keep in a list.
- Do not commit inside the loop. That ends the question, and the next batch fails.

### Better: let the database count

```python
select(func.count()).where(Visit.room == "Room 7")
```

### Writing: a list instead of objects

```python
for batch in batched(new_visits(how_many), size, strict=False):
    session.execute(insert(Visit), list(batch))
session.commit()
```

- `insert(Visit)` with a **list of dictionaries** makes no objects. The Session has nothing to remember.
- `batched` comes from Python's `itertools`. It cuts something long into pieces of 5,000. `strict=False` allows a shorter last piece.
- `new_visits` uses `yield` (lesson 5), so the whole file is never in memory.

### The quickest way: COPY

```python
cursor = connection.connection.cursor()
with cursor.copy("COPY visits (member_id, room) FROM STDIN") as copy:
    for facts in new_visits(how_many):
        copy.write_row((facts["member_id"], facts["room"]))
```

`COPY` is PostgreSQL's own command for large amounts. SQLAlchemy does not know it, so we ask for the connection of the driver, `connection.connection`. All rows flow through one single command. A **cursor** is here the driver's object that runs commands, as in lesson 25. It is not the bookmark of lesson 44. `FROM STDIN` means: the rows come from this program, and not from a file on the server. `write_row` sends one row.

```bash
uv run python -m lessons.lesson_45_large_data.step3_better
```

```text
count_room_7_in_batches      6667 visits, 3 MB of memory
count_room_7_in_the_database 6667 visits, 0 MB of memory
```

## 6. Make it fast

```bash
uv run python -m lessons.lesson_45_large_data.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

**Counting in 200,000 rows:**

| Way | Time | Extra memory |
|---|---|---|
| All objects at once | 4.83 s | 262 MB |
| In batches, with `yield_per` | 3.30 s | **3 MB** |
| The database counts | **0.07 s** | 0 MB |

**Adding rows:**

| Way | Rows each second |
|---|---|
| One commit for each row | 57 |
| Objects, with one commit | 4,299 |
| `insert` with lists of 5,000 | 7,330 |
| `COPY` | **88,714** |

Another run gave 114, 5,955, 9,411 and 125,627 rows each second. The computer was less busy then, but the order is the same. `COPY` is far ahead. And one commit for each row is always a mistake with large amounts.

## 7. Trade-offs

| Way | What it costs | When to use it |
|---|---|---|
| Objects | Slow for many rows | Up to some thousand rows. Rules in your Python code are used |
| `insert` with lists | No objects, so checks in your class do not run, and there are no cascades | Some thousand up to some hundred thousand rows |
| `COPY` | Only PostgreSQL. As with `insert` and one commit, one bad row stops everything | Large files |
| `yield_per` | The connection is busy until you have finished | If Python really must see every row |

**One commit or many?** With one commit at the end, a crash leaves **nothing**. You can simply start again. With a commit after each batch, others are disturbed less (lesson 43). But then you must know how far you came.

Check the rows **before** `COPY`. Pydantic does not see them by itself.

## What changed in the Smart Library

Nothing. Our lists have a limit since lesson 9, and the books and loans have pages since the last lesson. So no visitor can make the app load a whole table. That was the most important protection.

## Remember

- Must the rows travel at all? The database can count, add and choose.
- Few trips with many rows, and few commits.
- `yield_per` for reading, lists or `COPY` for writing.
- A Python object is much larger than its row.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/orm/queryguide/api.rst`, "Fetching Large Result Sets with Yield Per"
- `reference/sqlalchemy/doc/build/orm/queryguide/dml.rst`, "ORM Bulk INSERT Statements"
- [psycopg: Using COPY](https://www.psycopg.org/psycopg3/docs/basic/copy.html). We checked our use of it only by running it.
- The numbers come from real runs of [measure.py](measure.py). Each memory number comes from a new process.
- [test_lesson.py](test_lesson.py) checks the claims.
