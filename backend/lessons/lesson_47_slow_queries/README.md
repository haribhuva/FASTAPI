# Lesson 47: Slow query logs and read replicas (optional)

After this lesson you can find the questions that cost your database the most, and explain what a second database for reading can do, and what it cannot.

> All numbers come from real runs with PostgreSQL 16.16, installed directly on a computer, without Docker.

## 1. The problem

"The library is slow today." Which question is it? There are fifty different ones in the code. In lesson 41 you learned to repair a slow question. But first you must **find** it. Guessing costs days.

## 2. First principles

Three different things can be slow, and each needs its own tool:

| What | Example | Who sees it |
|---|---|---|
| One question is slow | A search through the whole table | A **slow query log** |
| A small question is asked too often | N+1 (lesson 33) | Something that **counts** |
| Everything is slow, because the server is full | Too many readers | The processor. Perhaps a **second database** |

(A *query* is a question to the database.)

**In the library:** you can write down each visitor who stood at the desk for more than ten minutes. But somebody who comes 3,000 times for ten seconds is not on that list, although this person keeps the desk busy all day.

**Where this picture stops being accurate:** a librarian would notice this person. A program does not, unless you count.

## 3. Make it work

SQLAlchemy can call our function before and after each command. From [step1_works.py](step1_works.py):

```python
def begin(connection, cursor, command, values, context, many) -> None:
    context.started = time.perf_counter()


def end(connection, cursor, command, values, context, many) -> None:
    needed = time.perf_counter() - context.started
    if needed > limit:
        logger.warning("%.0f ms: %s", needed * 1000, command)


event.listen(engine, "before_cursor_execute", begin)
event.listen(engine, "after_cursor_execute", end)
```

`context` belongs to this one command. So it is a good place for the starting time, even if many threads work at once.

A normal day has 3 slow searches, and one page that asks for 3,000 books one by one.

```bash
uv run python -m lessons.lesson_47_slow_queries.step1_works
```

```text
library.slow 82 ms: SELECT count(*) FROM books WHERE title LIKE %(part)s
library.slow 72 ms: SELECT count(*) FROM books WHERE title LIKE %(part)s
library.slow 70 ms: SELECT count(*) FROM books WHERE title LIKE %(part)s
```

One gap: if a command fails, SQLAlchemy does not call `end`. So a question that a time limit has stopped is missing here. The app closes this gap with a third event, `handle_error`.

PostgreSQL can write such a log too. Its setting is `log_min_duration_statement`. It is switched off by default.

## 4. Make it break

```bash
uv run python -m lessons.lesson_47_slow_queries.step2_breaks
```

```text
duration: 0.015 ms  execute <unnamed>: SELECT $1 AS email
parameters: $1 = 'ana@example.com'
the slow question, once: 84 ms
the small question, 3,000 times: 2609 ms
```

1. **The log of the server contains private values.** Here it is an email address. Logs are copied, sent and kept for a long time. (`client_min_messages = log` only sends us a copy of the lines, so that you can see them here.) With `log_parameter_max_length = 0`, PostgreSQL leaves out these values. But values that somebody wrote directly into the SQL text still appear.
2. **The blind spot.** The page with 3,000 small questions needed 2.6 seconds, thirty times more than the slow search. The log from step 1 did not mention it at all.

## 5. Make it right

### Count, and add up

PostgreSQL brings an **extension** that does it: `pg_stat_statements`. (An extension is an extra part that you switch on for each database.) It puts all questions of the same kind together, and replaces the values by `$1`. It must be loaded when the server starts. So [compose.yaml](../../compose.yaml) has a new line:

```yaml
command: postgres -c shared_preload_libraries=pg_stat_statements
```

Run `docker compose up --detach --wait` again. Docker makes a new container, and your books stay in the volume. (We tested this setting with a PostgreSQL that runs without Docker. The Docker command was not run.)

[step3_better.py](step3_better.py) switches it on with `CREATE EXTENSION` in the practice database (do the same once in your own), and asks for the most expensive questions:

```bash
uv run python -m lessons.lesson_47_slow_queries.step3_better
```

```text
    3 x  75.31 ms =  226 ms  SELECT count(*) FROM books WHERE title LIKE $1
 3000 x   0.03 ms =   95 ms  SELECT title FROM books WHERE id = $1
```

Read this carefully. For the **server**, the small question is cheap: only 95 ms in all. But our app waited 2,609 ms for it. The rest is the way there and back, and the work of Python, 3,000 times.

So look at two things: a large **total**, and a surprising number of **calls**. A page that shows 3,000 titles should ask once.

### A second database for reading

Perhaps every question is good, and the server is still full. Then a **read replica** can help. It is a second PostgreSQL. It receives every change from the main one, and repeats it. Reading can be spread over both. Writing always goes to the main one.

The changes arrive **a little later**. That is the catch. [step4_replica.py](step4_replica.py) shows it with a model: the "replica" is only a second table, and `catch_up` copies the new rows by hand. The second table lives in a **schema**, a named folder for tables. `search_path=copy` tells the second engine to look in this folder, and `default_transaction_read_only=on` forbids it to write.

```bash
uv run python -m lessons.lesson_47_slow_queries.step4_replica
```

```text
Ana adds a book. She sees 0 books
With the rule: Ana sees 2 books
Ben sees 0 books
A moment later: Ben sees 2 books
```

Ana adds a book, and it is not there. She adds it again, and now there are two. The rule against this is called **read your own writes**:

```python
if wrote_at is not None and time.monotonic() - wrote_at < self.delay:
    return self.main
return self.copy
```

Whoever has just changed something reads from the main database for a while. Ben may see the old list for a moment. That hurts nobody.

`delay` must be longer than the replica is late. So it is a good guess, and not a promise. And `wrote_at` lives in the memory of one program. If the app runs several times, all copies must share it.

And never make a **decision** from the replica. "Is there still a copy?" belongs to the main database, inside the transaction (lesson 39).

## 6. Make it fast

How late is a real replica? We set one up on the same computer (6 cores, 14 GB of memory), and measured it. This program is not part of the lesson.

| Situation | How long until the replica had it |
|---|---|
| 300 small changes, one after another | middle 0.74 ms, longest 2.5 ms |
| After one change with 3 million rows | about 1.3 s |

In 7 of 300 cases, the first look at the replica did not find the new row. So your tests will nearly always pass, and a visitor will find the mistake. Over a network, the delay is longer.

And how much does our own log cost? It reads the clock twice for each question. Compared with a trip to the database, that is almost nothing.

## 7. Trade-offs

| Tool | What it costs | When not to use it |
|---|---|---|
| Slow log in the app | Sees only this app | It is always a good beginning |
| Slow log of the server | Private values, if you are not careful | With a limit of 0 on a busy server. The log becomes huge |
| `pg_stat_statements` | A restart, and a little memory | There is hardly a reason against it |
| Read replica | A second server, and answers that may be old | Before you have repaired your questions, and used a cache (lesson 72) |

A replica does not make writing faster. And it is **not a backup**: if you delete a table by mistake, the replica deletes it too, a moment later.

## What changed in the Smart Library

- [app/slow_questions.py](../../app/slow_questions.py) writes a warning for each question that needs more than half a second. It writes only the command, never the values. Questions that a time limit has stopped are reported too.
- [app/database.py](../../app/database.py) sets `hide_parameters=True`. Without it, SQLAlchemy writes the values into the text of its errors, and so into the log. (PostgreSQL's own message can still show one, for example the email address that exists already. We come back to this in lesson 67.)
- [compose.yaml](../../compose.yaml) loads `pg_stat_statements`.
- There is no replica. One database is enough for us.

## Remember

- First find, then repair.
- A slow log does not see small questions that come too often. Count the calls.
- Values in logs may be private.
- A replica is always a little late. Whoever wrote must read from the main database.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [PostgreSQL: Error Reporting and Logging](https://www.postgresql.org/docs/16/runtime-config-logging.html)
- [PostgreSQL: pg_stat_statements](https://www.postgresql.org/docs/16/pgstatstatements.html)
- [PostgreSQL: Log-Shipping Standby Servers](https://www.postgresql.org/docs/16/warm-standby.html), about real replicas
- `reference/sqlalchemy/lib/sqlalchemy/engine/events.py`, about `before_cursor_execute`
- [test_lesson.py](test_lesson.py) checks the claims.
