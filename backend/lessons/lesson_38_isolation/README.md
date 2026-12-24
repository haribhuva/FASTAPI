# Lesson 38: ACID and isolation levels

After this lesson you can explain what other visitors see while you are working, and choose how strict the database should be.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

There must always be a librarian on duty. Asha and Ravi both want to go home. Asha looks: two are on duty, so one may go. At the same moment, Ravi looks: two are on duty, so one may go. Both go. Nobody is left.

Neither of them made a mistake. The program is correct too, if only one person uses it at a time. The mistake exists only because two things happened **at the same time**.

## 2. First principles

You know transactions since lesson 27: all or nothing. The full promise of a database has four letters, **ACID**:

| Letter | Word | The promise |
|---|---|---|
| A | Atomicity | All of it, or nothing |
| C | Consistency | The rules of the tables are kept, such as `CHECK` and foreign keys |
| I | Isolation | Transactions at the same time do not disturb each other |
| D | Durability | What was committed survives a power cut |

A, C and D are simply kept. **Isolation is different: you can choose how much of it you want.** Complete isolation would be easy if everybody waited in one queue. But then the library would be slow. So there are levels.

| Level in PostgreSQL | What your transaction sees |
|---|---|
| `READ COMMITTED`, the **default** | For **each command**, everything that is committed at that moment |
| `REPEATABLE READ` | For the **whole transaction**, one picture, taken at its first command |
| `SERIALIZABLE` | The same picture. In addition, the result must be possible with a queue, one after the other |

(The standard has a fourth level, `READ UNCOMMITTED`. In PostgreSQL, it works like `READ COMMITTED`.)

**In the library:** with the first level, you look at the shelves again and again, and they change while you count. With the second one, you count on a photo. With the third one, somebody at the door also checks whether your decisions fit together with those of all others.

**Where this picture stops being accurate:** nobody takes a photo. PostgreSQL keeps old versions of changed rows, and shows each transaction the versions that belong to it.

## 3. Make it work

In [step1_works.py](step1_works.py), Asha moves a copy from Dune to Emma. In the middle of it, the copy is nowhere. Ravi counts at exactly this moment, and again at the end.

```bash
uv run python -m lessons.lesson_38_isolation.step1_works
```

```text
Ravi counts: [5, 5]
```

Ravi never sees the missing copy. Work that is not committed is invisible to others, on **every** level.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) uses the default level.

**Mistake 1: a report that does not add up.** It asks for the total, and then for the list. In between, somebody adds two copies.

**Mistake 2: both go home.** From the file:

```python
def go_home(session: Session, name: str) -> bool:
    """You may go home if somebody else is on duty."""
    if session.scalar(ON_DUTY) < 2:
        return False
    ...
    session.scalars(me).one().on_duty = False
```

```bash
uv run python -m lessons.lesson_38_isolation.step2_breaks
```

```text
total and sum of the list: (5, 7)
still on duty: 0
```

The report says 5 at the top and 7 below. And nobody is on duty. No error in both cases.

The second mistake is called **write skew**. Both read the same facts, and then each changes a **different** row. So neither overwrites the other, and nobody notices.

## 5. Make it right

From [library.py](library.py). A Session gets a level through its engine:

```python
return Session(engine.execution_options(isolation_level=level))
```

This does not make a second engine with a second pool. It is the same engine, with another setting.

```bash
uv run python -m lessons.lesson_38_isolation.step3_better
```

```text
total and sum of the list: (5, 5)
Ravi: could not serialize access due to read/write dependencies among transactions
Ravi tries again: False
```

- The report with `REPEATABLE READ` has one picture. It fits together. The two new copies are missing, but it is a true picture of one moment.
- With `SERIALIZABLE`, Asha goes home. Ravi's commit is **refused**. When Ravi asks again, the answer is a clear "no".

`REPEATABLE READ` would not help against write skew. Our test shows it.

### No is an answer: try again

With the stricter levels, this error is normal. It means: "you were unlucky, please begin again". So each program that uses them needs a second try. From [step3_better.py](step3_better.py):

```python
for attempt in range(1, attempts + 1):
    with open_new() as session:
        try:
            result = job(session)
            session.commit()
            return result
        except DBAPIError as error:
            if not must_try_again(error) or attempt == attempts:
                raise
    # Wait a little, and not all for the same time, or they meet again.
    time.sleep(random.uniform(0, 0.01 * 2**attempt))
```

- `def run_safely[Result](...)`: the name in the square brackets stands for "whatever the job returns".
- We call it like this: `run_safely(strict, lambda s: go_home(s, "Ravi"))`. `strict` is a function that opens a new Session. `lambda s: ...` is a tiny function that receives `s`, the Session.
- `job` is a function. It contains **everything**, from the first question on. The old answers are out of date, so repeating only the last command would be wrong.
- `must_try_again` looks at the error's code, its `sqlstate`. `40001` means "refused, begin again". The next lessons use `40P01` too. All other errors are real errors.
- The waiting time is random, and grows with each try. `random.uniform(a, b)` picks a number between a and b. `2**attempt` is 2, 4, 8, 16 and so on.
- After five tries, we give up. Never try for ever.

**A job may run twice. So it must not send letters or take money.** Do that after the commit.

## 6. Make it fast

What does strictness cost? Eight librarians add 50 copies each. So at the end, there must be 400 more. First everybody has a book of their own, and then all use the same one.

```bash
uv run python -m lessons.lesson_38_isolation.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Level | Books | Time | Tries | Copies added |
|---|---|---|---|---|
| `READ COMMITTED` | own | 2.31 s | 400 | 400 |
| `READ COMMITTED` | the same | 2.59 s | 400 | **50** |
| `REPEATABLE READ` | own | 2.14 s | 400 | 400 |
| `REPEATABLE READ` | the same | 6.33 s | 546 | 400 |
| `SERIALIZABLE` | own | 6.80 s | 547 | 400 |
| `SERIALIZABLE` | the same | 9.05 s | 582 | 400 |

- **The default level lost most of the copies.** Each one read a number, added 1 in Python, and overwrote the work of others. This is a **lost update**. The next lesson is about it.
- The strict levels lost nothing. When all wanted the same book, they needed more tries and more time.
- `SERIALIZABLE` refused some transactions even with separate books. In a small table, PostgreSQL watches larger parts than one row. It would rather refuse too many than one too few.

For this test we allowed 1,000 tries, so that no job gives up. The times jump around a lot between runs, because the waiting is random. In an earlier run, the default level saved 51 of 400 copies, and the strict levels again all 400.

## 7. Trade-offs

| Level | What it costs | When to use it |
|---|---|---|
| `READ COMMITTED` | You must protect some places yourself | Nearly always. Our app stays with it |
| `REPEATABLE READ` | A second try, if you also write | A report with several questions |
| `SERIALIZABLE` | More tries, and **every** writer must use it | Rules about several rows, like "somebody must be on duty" |

SQLite has no such choice in this form. One more reason to test with PostgreSQL.

## What changed in the Smart Library

Nothing yet. But now we have a name for its weak point: lending the last copy. The next lesson repairs it.

## Remember

- ACID: all or nothing, the rules hold, no disturbance, and it survives.
- Uncommitted work is always invisible to others.
- `READ COMMITTED` looks again with each command. `REPEATABLE READ` keeps one picture.
- `SERIALIZABLE` also stops decisions that do not fit together.
- Strict levels need a second try of the **whole** job.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Transaction Isolation](https://www.postgresql.org/docs/16/transaction-iso.html)
- [PostgreSQL: Serialization Failure Handling](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html), about the codes, and about trying the whole transaction again
- `reference/sqlalchemy/doc/build/core/connections.rst`, "Setting Transaction Isolation Levels including DBAPI Autocommit"
- [test_lesson.py](test_lesson.py) checks the claims.
