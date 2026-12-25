# Lesson 83: Queues, and one app or many

After this lesson the library has a real job queue, and you know why you should not cut an app into pieces too early.

> You need PostgreSQL for this lesson: `docker compose up --detach --wait` (lesson 36).

## 1. The problem

After each loan, the member should get a letter: "Please bring the book back by 29 March."

If you send it during the visit, everybody waits for the mail service. If this service is down, nobody can borrow books. With a background task (lesson 23), the visitor does not wait. But if the app stops at this moment, the letter is lost, and nobody ever finds out.

In lesson 23 we built a small queue with files. It had a list of weaknesses: only one worker, all tries within a moment, a crash was not counted. Today we build a real one.

Then somebody says: "With this, we could make a letter service, a member service and a loan service!" Should we?

## 2. First principles

A **queue** separates two moments: when work is **ordered**, and when it is **done**.

Three questions decide whether a queue is good:

1. **Can the order get lost?** The loan is saved, but the job is not. Or the other way round: there is a letter for a loan that never happened.
2. **Can two workers take the same job?**
3. **What happens if a worker dies in the middle?**

You know the tools for all three already, because our database can do them: **transactions** (lesson 27), **locks** (lesson 39) and **tries with a pause** (lesson 74). So a table in PostgreSQL is enough. We need no new program.

```mermaid
flowchart LR
    V[visitor borrows] --> T["one transaction:<br/>loan + job"]
    T --> D[(PostgreSQL)]
    D --> W1[worker 1]
    D --> W2[worker 2]
    W1 --> L[letter]
    W2 --> L
```

**In the library:** the librarian writes the loan into the book, and in the same moment puts a note into the box "letters". Later, a colleague takes notes out of the box.

**Where this picture stops being accurate:** two colleagues cannot hold the same note in their hands. Two workers can very well read the same row.

## 3. Make it work

[step1_works.py](step1_works.py) takes the oldest job, does it, and deletes the row:

```bash
uv run python -m lessons.lesson_83_queues.step1_works
```

```text
20 jobs, 1 worker: 20 letters, 0 members got more than one
```

## 4. Make it break

The same code, but two workers:

```bash
uv run python -m lessons.lesson_83_queues.step2_breaks
```

```text
20 jobs, 2 workers: 39 letters, 19 members got more than one
```

Both read the oldest row. Both send the letter. Then both delete. Almost everybody gets two letters. (Your number may be a little different.)

## 5. Make it right

### Take a job, and nobody else gets it

From [app/jobs.py](../../app/jobs.py):

```python
question = (
    select(Job)
    .where(Job.run_at <= now, Job.tries < MOST_TRIES)
    .order_by(Job.run_at, Job.id)
    .limit(1)
    .with_for_update(skip_locked=True)
)
job = db.scalar(question)
if job is not None:
    job.tries += 1
    job.run_at = now + BORROWED
db.commit()
```

`with_for_update` locks the row, as in lesson 39. New is **`skip_locked`**: if another worker is just holding the row, do not wait for it. Take the next one.

Then the worker **borrows** the job. It moves `run_at` five minutes into the future, and commits. During this time, nobody else sees the job. When the work is done, the row is deleted.

Why do we not simply hold the lock until the letter is sent? Then a transaction would stay open for a long time, and with it a connection. In our app, PostgreSQL even closes it after 30 seconds without a question (lesson 46).

```bash
uv run python -m lessons.lesson_83_queues.step3_better
```

```text
20 jobs, 2 workers: 20 letters, 0 members got more than one
the next worker finds a job: False
five minutes later: True 1 letters, 0 members got more than one
```

The last two lines show a worker that **died** after it had borrowed a job. At first, the job is hidden. After five minutes, it is there again, and another worker does it.

### If it goes wrong

- The try is counted **before** the work. So a job that kills its worker does not come back for ever.
- After a failure, the job waits at most 30 seconds, then at most 1 minute, 2 minutes and 4 minutes. It is never exactly the same time (jitter, lesson 74).
- After five tries, it stays in the table, and nobody touches it any more. A line with ERROR is in the log. A person must look at it.
- If the last try **kills** the worker, nobody writes this line. So also ask the table.

You find such jobs with this question. (After the last failure, it can take up to 8 minutes until they appear, because `run_at` is still in the future.)

```sql
SELECT * FROM jobs WHERE tries >= 5 AND run_at <= now();
```

### The loan and its job, or nothing

This is the best part, and it is one line in [app/loans.py](../../app/loans.py), **before** the commit:

```python
add_job(db, "loan_letter", letter)
db.commit()
```

Loan and job are in **one** transaction. There is never one without the other. If the queue were another program, this would be difficult: the loan could be saved, and then the connection to the queue breaks. (Then one also writes the job into the database first, and carries it over later. This is called an **outbox**.)

### At least once

A worker sends the letter, and dies **before** it deletes the row. Five minutes later, the letter goes out again.

No queue in the world can prevent that. It can promise "at least once" or "at most once". For us, twice is better than never. If a job must not happen twice, such as a payment, then send a key along that stays the same: the number of the job. The other side recognises the repetition (lesson 40).

### The worker

[app/worker.py](../../app/worker.py) is a program of its own, with the same code and the same settings:

```bash
uv run python -m app.worker
```

If you borrow a book now, you see within a second:

```text
INFO library.worker [-] the worker is waiting for jobs
INFO library.jobs [-] letter for member=1, due on 2026-03-29
```

(Your date will be another one.) We have no mail service, so our "letter" is only this line. If the worker is asked to stop, it finishes its job first (lesson 75). In [compose.yaml](../../compose.yaml), it has its own box. There, `stop_grace_period: 5m` gives it the time. Without it, Docker would kill it after 10 seconds.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_83_queues.measure
```

Each letter needs 50 ms, and almost all of that is waiting for the mail service.

| Workers | Letters in each second |
|---|---|
| 1 | 17 |
| 2 | 33 |
| 4 | 59 |
| 8 | 97 |

If the box fills up faster than it is emptied, start another worker. But do the letters come too late at all? Watch **how old the oldest waiting job is**. This number says more than how many there are.

## One app, or many?

Our library is a **monolith**: one program with everything in it. **Microservices** are many small programs, each with its own database. They talk over the network.

What happens if `member_name(7)` moves into its own service? We measured it on the **same** computer:

| | Time for one call |
|---|---|
| A function | less than 0.001 ms |
| The same, as a service | about 2.4 ms |

The time is not even the worst part. A function call always arrives. A call over the network can fail. So you need everything from lessons 74 and 75: time limits, tries, a fuse. And:

- **No common transaction.** Loan and member are in two databases. "All or nothing" (lesson 38) is gone.
- **No foreign key** between the two.
- **More can be down.** Suppose each service works 99.9% of the time, and one visit needs five of them. Then `0.999 × 0.999 × 0.999 × 0.999 × 0.999` = 99.5%. That is about 3.6 hours of trouble in a month, and not 43 minutes.
- **One error, five logs.** You need traces (lesson 77) to find anything.

So why does anybody do it? Because of **people**. If fifty teams change one program, they stand in each other's way. With services, each team releases when it wants. Other good reasons: one part needs quite different machines, or must be locked away especially well.

**Our advice:** one app, with clean borders inside, such as our files `books.py`, `loans.py` and `members.py`. If a part must leave one day, it is easy to cut along such a border. A **worker** is often all the separation that you need: the same code, the same database, but its own process.

## 7. Trade-offs

| Way | What it costs | When not to use it |
|---|---|---|
| A queue in PostgreSQL | More questions to your database | With many thousands of jobs in a second |
| A finished queue for Python with Redis, such as Celery or RQ | One more program. Loan and job are not in one transaction | If a table is enough |
| A service for messages (RabbitMQ, Kafka) | Much to learn and to run | For one small app |
| Microservices | Everything above | For one small team |

## What changed in the Smart Library

- [app/jobs.py](../../app/jobs.py) and [app/worker.py](../../app/worker.py) are new, and there is a table `jobs`. Run `uv run alembic upgrade head`.
- `POST /loans` writes a letter down, in the same transaction.
- The job has only **numbers** of the member and the book. The worker looks up the rest. So no email address stands in the queue, and if a member changes theirs, the letter goes to the right one.
- `compose.yaml` has a `worker`, and [deploy/release.sh](../../deploy/release.sh) renews it.
- [app/test_jobs.py](../../app/test_jobs.py) lets four workers empty one queue.

Two things stay open: nobody counts the waiting jobs in the metrics yet (that is an exercise), and a job of another kind that needs more than five minutes would be done twice.

## Remember

- Save the job in the same transaction as its reason.
- `FOR UPDATE SKIP LOCKED`: each worker takes another job.
- Count the try before the work.
- "At least once" is normal. So a job must bear a repetition.
- Services solve problems of large teams. They bring the problems of the network.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: SELECT, the locking clause](https://www.postgresql.org/docs/16/sql-select.html#SQL-FOR-UPDATE-SHARE): `SKIP LOCKED` "can be used to avoid lock contention with multiple consumers accessing a queue-like table"
- [Martin Fowler: Monolith First](https://martinfowler.com/bliki/MonolithFirst.html)
- [microservices.io: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html)
- [test_lesson.py](test_lesson.py) checks the claims.
