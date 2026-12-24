# Lesson 46: Pool size, empty pools and time limits

After this lesson you can stop your app from running out of connections, and choose the size of the pool with a reason.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

The Smart Library asks another library: "do you have this book?" Normally the answer comes at once. Today the other library is slow.

Suddenly **our whole app** stands still. Even pages that never ask the other library do not open. The log says `QueuePool limit reached`. Somebody writes `pool_size=200`. Now the database refuses everybody: `too many clients already`.

## 2. First principles

A pool lends a few open connections to many visitors (lesson 27). So one question decides everything: **how long does each visitor keep a connection?**

```text
connections in use = visits each second × seconds that each one keeps it
```

- 100 visits each second, 0.02 seconds each: **2** connections are busy.
- 100 visits each second, 0.32 seconds each: **32** connections are busy.

The number of visitors is the same. Only the holding time has changed.

There is a second limit, at the other end. In PostgreSQL, each connection is a process of its own, with its own memory. By default, the server allows 100 (`max_connections`). **All** programs share them.

**In the library:** there are three phones to the archive. If each person speaks for a moment, three phones serve a whole crowd. But if one person says "please hold the line", and goes for a coffee, a phone is lost.

**Where this picture stops being accurate:** more phones do not make an archive quicker. The processor of the database can only do as many calculations at once as it has cores.

## 3. Make it work

In [step1_works.py](step1_works.py), 30 visitors come at once. There are three connections, and each question needs 0.02 seconds.

```python
practice_database(pool_size=3, max_overflow=0, pool_timeout=1)
```

- `pool_size=3`: three connections stay open.
- `max_overflow=0`: no extra ones when it is busy. (The default is 10.)
- `pool_timeout=1`: wait at most one second for a free one. (The default is 30.)

```bash
uv run python -m lessons.lesson_46_pool.step1_works
```

```text
{'ok': 30} after 0.31 s
Pool size: 3  Connections in pool: 3 Current Overflow: 0 Current Checked out connections: 0
```

Everybody was served. `engine.pool.status()` shows that all three connections came back.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) asks the slow library while it holds the connection:

```python
with engine.connect() as connection:
    connection.execute(text("SELECT 1"))
    ask_other_library()  # The mistake: the connection does nothing here.
```

```bash
uv run python -m lessons.lesson_46_pool.step2_breaks
```

```text
{'ok': 12, 'TimeoutError': 18} after 1.30 s
after 96 connections: sorry, too many clients already
```

1. **An empty pool.** Each visitor kept a connection for 0.3 seconds, and used it for almost nothing. In one second, only four rounds of three could begin. The other 18 got an error. The database had nothing to do all this time!
2. **A full server.** With a huge pool, the server itself refuses. We got only 96 of the 100, because our program had four others open already. Your number is smaller if other programs are connected.

## 5. Make it right

All of this is in [step3_better.py](step3_better.py).

### Give the connection back before you wait

```python
def wait_without_connection(engine: Engine) -> None:
    quick_question(engine)  # the connection goes back at the end of "with"
    ask_other_library()
```

This is the real repair. With a `Session`, the connection goes back at `commit()`, at `rollback()`, or at the end of its `with`. **It does not go back after a `SELECT`.**

### Put a limit on every kind of waiting

| Setting | What it limits |
|---|---|
| `pool_timeout` | Waiting for a free connection |
| `connect_timeout` | Waiting until the server answers at all |
| `lock_timeout` | Waiting for a lock (lesson 43) |
| `statement_timeout` | The whole time of one command |
| `idle_in_transaction_session_timeout` | An open transaction in which nothing happens |

The first one belongs to SQLAlchemy, and the second one to the driver. The last three belong to PostgreSQL. We send them while connecting. `-c` means "set this":

```python
LIMITS = "-c statement_timeout=500 -c idle_in_transaction_session_timeout=500"
create_engine(url, connect_args={"options": LIMITS})
```

Numbers without a unit are milliseconds.

### Check a connection before you use it

If the database restarts, dead connections stay in the pool. With `pool_pre_ping=True`, SQLAlchemy asks "are you still there?" each time it lends one. If not, it opens a new one.

```bash
uv run python -m lessons.lesson_46_pool.step3_better
```

```text
{'ok': 30} after 0.46 s
canceling statement due to statement timeout
the server was restarted: nobody noticed
```

The same three connections, the same slow library, and all 30 visitors are served. (We did not really restart the server. The program cuts one waiting connection with `pg_terminate_backend`.)

## 6. Make it fast

Would a larger pool be quicker? [measure.py](measure.py) lets 40 visitors ask 600 questions. Each one is a small calculation, so the processor has work.

```bash
uv run python -m lessons.lesson_46_pool.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4. The app and the database share it.

| Connections | Questions each second, run 1 | Run 2 |
|---|---|---|
| 1 | 78 | 80 |
| 2 | 152 | 141 |
| 5 | **343** | **338** |
| 10 | 342 | 243 |
| 20 | 391 | 357 |
| 40 | 372 | 387 |

From 1 to 5, each new connection helps. After that, eight times as many bring little: 372 and 387 instead of 343 and 338. The six cores are busy, and more connections only stand in line at another place. The 243 shows how much one run can differ from the next.

If your questions wait for a slow disk, some more connections can help. **Measure it with your own questions.**

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| Small pool | Visitors wait when it is busy | If questions wait for the disk, and the server still has free power |
| Large pool | Memory on the server, and soon its limit | As a repair for connections that are held too long |
| Short time limits | A slow but honest report is stopped too | For migrations and night jobs. Give them their own engine |
| `pool_pre_ping` | One tiny extra question for each visit | If a few errors after a restart do not matter |

**The sum that you must check:**

```text
copies of the app × (pool_size + max_overflow) < max_connections
```

If the app runs four times, with a pool of 5 each, it needs up to 20. Leave some free for migrations, and for yourself: you want to get in when there is trouble.

## What changed in the Smart Library

- [app/settings.py](../../app/settings.py) has `database_pool_size`, with the default 5. It is in `.env.example` too.
- [app/database.py](../../app/database.py): with PostgreSQL, the engine of the app has all the limits above. Migrations do not get them, because they may need longer.
- [app/errors.py](../../app/errors.py): if no connection is free within five seconds, or if somebody else holds a lock for so long, the visitor gets **503** with the code `library_busy`. 503 means "not now". The header `Retry-After: 5` says when to try again. This is more honest than a 500.

Visitors whose question is stopped by `statement_timeout` still get a 500 with an error number. That is right: such a question is our mistake.

## Remember

- Connections in use = visits each second × holding time.
- Never wait for somebody else while you hold a connection.
- Every kind of waiting needs a limit.
- More connections than the database can work on only move the queue.
- Add up the pools of all copies of the app.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/sqlalchemy/doc/build/core/pooling.rst`, about `pool_size`, `max_overflow` and "Disconnect Handling - Pessimistic"
- [PostgreSQL: Client Connection Defaults](https://www.postgresql.org/docs/16/runtime-config-client.html), about the time limits
- [PostgreSQL: Connections](https://www.postgresql.org/docs/16/runtime-config-connection.html), about `max_connections`
- [test_lesson.py](test_lesson.py) checks the claims. The numbers come from real runs of the programs.
