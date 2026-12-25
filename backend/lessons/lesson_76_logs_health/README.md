# Lesson 76: Structured logs and health checks

After this lesson programs can read your log, and a guard knows whether your app is well.

## 1. The problem

It is Sunday, and nobody is in the office. Two things happen.

A visitor writes: "I got an error 500 this morning." You search the log for `500`. You find 4,000 lines. Most of them are book number 500, or visits that took 500 milliseconds.

And the database has a short break. The computer that looks after your app sees: "The app is sick!" It throws the app away, and starts a new one. This one is sick too. Away with it. When the database comes back after a minute, there is **no app any more** that is ready.

## 2. First principles

Until now, people read our log. But a library with four copies of the app writes thousands of lines each hour. **Programs** must be able to read them. A program does not understand sentences. It needs **fields**: the status is 500, the path is `/loans`.

A log line with fields is called a **structured log**. We take JSON, which you know since lesson 7.

And a program that looks after your app asks it a question from time to time. This is a **health check**. There are **two** questions, because there are two decisions:

| Question | If the answer is no |
|---|---|
| **Live**: does the app itself still work? | Throw it away, and start a new one |
| **Ready**: can it serve visitors now? | Leave it alone, but send it nobody |

The mistake on Sunday was to mix them up. A new start does not repair a database.

**In the library:** a clerk stands at the counter, but the archive is closed. Do you send the clerk home and hire a new one? No. You put up a sign: "Please wait."

**Where this picture stops being accurate:** a clerk would tell you by themselves that something is wrong. An app says nothing until somebody asks.

## 3. Make it work

[step1_works.py](step1_works.py) writes lines as we did until now. And its health check always says yes.

```bash
uv run python -m lessons.lesson_76_logs_health.step1_works
```

```text
INFO [a1] GET /books 200 12.5 ms
INFO [a2] GET /books/500 404 3.1 ms
INFO [a3] POST /loans 500 48.0 ms
INFO [a4] GET /books 200 1500.2 ms
INFO [a5] GET /loans 500 51.3 ms
```

For five lines and one person, this is wonderful.

## 4. Make it break

In [library.py](library.py) there is a small guard. It looks after four copies of the app, as real programs do.

```bash
uv run python -m lessons.lesson_76_logs_health.step2_breaks
```

```text
search for 500:
   INFO [a2] GET /books/500 404 3.1 ms
   INFO [a3] POST /loans 500 48.0 ms
   INFO [a4] GET /books 200 1500.2 ms
   INFO [a5] GET /loans 500 51.3 ms
always yes: copies that get visitors: 4
asks the database: starts of each copy: [11, 11, 11, 11]
```

1. **The search** finds four lines. Only two are errors.
2. **A check that always says yes.** The database is gone, and all four copies still get visitors. Each visitor sees an error.
3. **A check that asks the database, for both questions.** The guard started each copy again, ten times. All connections, all warm caches: gone, for nothing.

## 5. Make it right

### Lines with fields

From [step3_better.py](step3_better.py):

```python
return json.dumps(facts)
```

It is that simple. Each line is one JSON object:

```text
{"level": "INFO", "request_id": "a3", "method": "POST", "path": "/loans", "status": 500, "ms": 48.0}
```

Now "status is 500" is an exact question. So is "longer than a second", which you could not search for in text at all.

**One event, one line.** An error text of Python has many lines. A program that collects logs would take them for many events. In JSON, a line break becomes `\n`, and everything stays together.

The rules from lesson 67 are still true: no secrets, and nothing that somebody has typed. In fields, they are even easier to find for a thief.

### Two questions

```python
def live(copy: Copy) -> bool:
    return True


def ready(copy: Copy) -> bool:
    return copy.database.well
```

`live` returns simply `True`? Yes. If the app is stuck, it cannot answer **at all**, and the guard notices that after its time limit. The answer itself is the proof.

**Write it as a normal `def`.** Then it needs a helper thread, like all our pages. If all helper threads hang, "live" hangs too, and the guard sees it. As an `async def`, it would still answer "alive", although nobody else is served.

```bash
uv run python -m lessons.lesson_76_logs_health.step3_better
```

```text
status 500: ['a3', 'a5']
over 1 s:   ['a4']
a good day:        4 copies get visitors
without database:  0 copies get visitors
well again:        4 copies get visitors
starts of each copy: [1, 1, 1, 1]
```

As soon as the database is well, all four serve again at once. Nobody had to start anything.

**What belongs into "ready"?** Only what the app really cannot do without. Our app also works without Redis. If "ready" asked for Redis too, a broken cache would close the whole library.

## 6. Make it fast

```bash
uv run python -m lessons.lesson_76_logs_health.measure
```

| Line | Time to write it | Size |
|---|---|---|
| Text | 2.6 µs | 32 letters |
| JSON | 13.1 µs | 99 letters |

Five times slower, and three times as large. But 13 µs is about a hundredth of the time of the quickest page. The size matters more: at a million visits each day, 100 MB instead of 32 MB. (Real lines are longer, because they also have a time and a long request number.) So also decide how long you keep them.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| JSON lines | Hard to read for people | While you develop. There, text is nicer |
| A line for each visit | Space. A health check every 10 seconds makes 8,640 lines each day that say nothing | Leave the good health checks out |
| "Ready" asks the database | A small question each time | If the database is asked by hundreds of copies |
| Checking very often | You notice trouble quickly, and also each hiccup | Let the guard act only after two or three failures |

**A danger:** all copies ask the same database. If it is gone, **no** copy is ready, and visitors see the error page of the guard instead of yours. For our app, that is all right, because it can do nothing without the database.

Health checks are open to everybody. So they say only "ready", and not which version of which database is broken.

## What changed in the Smart Library

- [app/health.py](../../app/health.py): `GET /health/live` and `GET /health/ready`. Without the database, "ready" answers 503 with the code `not_ready`.
- [app/settings.py](../../app/settings.py): `LIBRARY_LOG_FORMAT` is `text` or `json`.
- [app/request_facts.py](../../app/request_facts.py): with `json`, each line has the time, the level, the number of the request and the facts of the visit. Uvicorn's lines about crashes become JSON too. A good health check leaves no line.

Try it, and compare:

```bash
LIBRARY_LOG_FORMAT=json uv run uvicorn app.main:app --no-proxy-headers --no-access-log
```

## Remember

- People read sentences, and programs read fields.
- One event, one line.
- Live: would a new start help? Ready: can it serve now?
- Never let a sick database restart a healthy app.
- "Ready" asks only for what the app cannot do without.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Kubernetes: Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/). Kubernetes is a well-known guard. The two questions come from there.
- [The Twelve-Factor App: Logs](https://12factor.net/logs)
- [Python: logging](https://docs.python.org/3/library/logging.html)
- [test_lesson.py](test_lesson.py) and [app/test_health.py](../../app/test_health.py) check the claims.
