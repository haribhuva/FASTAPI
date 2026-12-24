# Lesson 40: Deadlocks and idempotency

After this lesson you can stop two programs from blocking each other, and a visitor can repeat a request without borrowing twice.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

**First story.** Asha moves a copy from "Dune" to "Emma". Ravi moves one from "Emma" to "Dune". Asha holds Dune and waits for Emma. Ravi holds Emma and waits for Dune. Both are polite, and both wait for ever.

**Second story.** Mira presses "borrow". The loan is saved. Then the train enters a tunnel, and the answer gets lost. Mira sees an error, and presses again. Now Mira has two copies.

Both stories lead to the same question: **may I simply try again?**

## 2. First principles

**Waiting in a circle.** A lock makes others wait. That is fine, as long as the one with the lock can finish. If everybody in a circle waits for the next one, nobody can finish. This is a **deadlock**.

```mermaid
flowchart LR
    A["Asha holds Dune"] -->|"waits for Emma"| R["Ravi holds Emma"]
    R -->|"waits for Dune"| A
```

**A lost answer.** If no answer comes, the visitor's program cannot know what happened. Perhaps the request never arrived. Perhaps only the answer got lost. Both look exactly the same. So it must ask again, and the second time must do no harm.

An action that you can repeat without another effect is called **idempotent**. You know the idea from lesson 7: `PUT` and `DELETE` are idempotent, and `POST` is not. To lend a book is a `POST`.

The solution: the visitor's program invents a **key** for each wish, such as `asha-monday-1`. It sends the same key with every try. The library remembers: "I have fulfilled this wish already. The answer was this."

**In the library:** you hand in a numbered slip. If you come back with the same slip, the librarian does not fetch a second book. You hear the same answer again.

**Where this picture stops being accurate:** two requests with the same slip can arrive at the same moment, at two desks. So the desks must share one list. That is the database again.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
lock = {"with_for_update": True, "populate_existing": True}
session.get_one(Book, source, **lock).copies -= 1
session.flush()
pause()  # here, others may come in between
session.get_one(Book, target, **lock).copies += 1
session.commit()
```

`**lock` hands over everything in the dictionary, as if we had written it there.

`pause` does nothing here. In the next step, we use it to stop at the worst moment.

```bash
uv run python -m lessons.lesson_40_idempotency.step1_works
```

```text
Dune and Emma: [49, 51]
```

## 4. Make it break

```bash
uv run python -m lessons.lesson_40_idempotency.step2_breaks
```

```text
moved
deadlock detected
Dune and Emma: [49, 51]
copies and loans: (3, 2)
```

**The deadlock:** PostgreSQL noticed the circle. It chose one of the two, stopped it, and let the other finish. (So you may also see `[51, 49]`.) But it does not look at once. It waits for one second first, the `deadlock_timeout`. During this second, nobody else can change these two books.

**The lost answer:** the last line shows two loans for one wish.

## 5. Make it right

### Always in the same order

From [step3_better.py](step3_better.py):

```python
books = {
    book_id: session.get_one(
        Book, book_id, with_for_update=True, populate_existing=True
    )
    for book_id in sorted([source, target])
}
```

Everybody locks the book with the **smaller number first**, wherever the copy goes. Now Asha and Ravi both begin with book 1. One of them gets it, and the other waits with **empty hands**. So there can be no circle.

Large programs lock many things, and one day somebody forgets the order. So you also need the second try from lesson 38. `run_safely` knows the code `40P01`, which means deadlock.

### A key for each wish

```python
wish = LendingKey(key=key)
session.add(wish)
try:
    session.flush()  # The primary key allows each key only once.
except IntegrityError:
    session.rollback()
    return session.get_one(LendingKey, key).answer
...
session.commit()  # The key, the answer and the loan are saved together.
```

Three things matter here:

1. **First the key, then the work.** Do not ask "is this key there?" and then add it. That would be the gap of lesson 39. We just add it, and the primary key refuses the second one.
2. **If both come at the same moment,** the second one waits at `flush` until the first one has finished. Then it is refused, and reads the finished answer.
3. **Everything in one transaction.** If the work fails, or if there is no copy, the key disappears too. So the visitor may try again with the same key.

```bash
uv run python -m lessons.lesson_40_idempotency.step3_better
```

```text
Dune and Emma after 100 moves: [50, 50]
lent: True
lent: True
copies and loans: (4, 1)
```

Two calls, two times "yes", and only one loan. (The app also checks that the content is the same. We left that out here.)

## 6. Make it fast

Two librarians make 25 moves each, in opposite directions. After a deadlock, they try again.

```bash
uv run python -m lessons.lesson_40_idempotency.measure
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4):

| Order of the locks | Time | Deadlocks |
|---|---|---|
| Any | 14.90 s | 14 |
| Always the same | 0.50 s | 0 |

Each deadlock costs about one second. A second run had only 5 of them, and took 5.88 s. The number is a matter of luck. With an order, it is always 0. The result was right in all cases. **So trying again makes it correct, and the order makes it fast.**

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A fixed order | Everybody must follow it | If you change only one row, there is no order |
| Trying again | Time, and the job may run twice | For jobs that send letters or take money |
| Idempotency keys | One more table, which grows | For requests that only read, and for `PUT` and `DELETE` |

## What changed in the Smart Library

`POST /loans` accepts a header `Idempotency-Key`. It is optional. Look at `reserve_key` and `lend` in [loans.py](../../app/loans.py), and at `LendingKey` in [models.py](../../app/models.py).

| The visitor sends | The answer |
|---|---|
| A new key | 201, and the book is lent |
| The same key, with the same book and member | The same answer. Nothing is lent |
| The same key, with **other** content | 422 `key_used_differently` |
| The same key, after an error such as 409 | A real new try |

We keep the whole answer in the table, as JSON. Why not only the number of the loan? When the book comes back, the loan is deleted. The old request must still not lend again.

The new table is [migration 0002](../../migrations/versions/0002_lending_keys.py). Run it with `uv run alembic upgrade head`.

**We found a deadlock in our own app, too.** `bring_back` first deleted the loan, and then changed the book. `DELETE /books/{book_id}` takes the book first, and then the database looks at its loans. That is the opposite order. Now everybody begins with the book.

Two things are still missing:

- Old keys should be deleted after some days. `created_at` is there for that. Such jobs come in a later part.
- A key should belong to one member, so that nobody can read a stranger's answer with a guessed key. For that, we need a login. It comes in part D.

## Remember

- A deadlock is a circle of waiting. PostgreSQL stops one of them, after a second.
- Lock in the same order everywhere.
- No answer does not mean that nothing happened.
- A key makes a wish repeatable. Save the key, the work and the answer together.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Explicit Locking](https://www.postgresql.org/docs/16/explicit-locking.html), section "Deadlocks"
- [PostgreSQL: Serialization Failure Handling](https://www.postgresql.org/docs/16/mvcc-serialization-failure-handling.html), about the code `40P01`
- The name `Idempotency-Key` is a habit of many well-known APIs. A proposal for a standard exists, but we did not check its present state.
- [test_lesson.py](test_lesson.py), [test_loans.py](../../app/test_loans.py) and [test_races.py](../../app/test_races.py) check the claims.
