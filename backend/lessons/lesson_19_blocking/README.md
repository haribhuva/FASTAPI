# Lesson 19: How one blocking call freezes everyone

After this lesson you can recognise a frozen event loop, measure it, and repair it in two ways.

## 1. The problem

The library's app is fast. Then you add one page that asks an old, slow service. It needs two seconds.

Soon other visitors complain. Pages that do almost nothing sometimes take two seconds too. You look at their code, and find nothing wrong with it.

The mistake is not in the page that is slow for them. It is in the page that somebody **else** visits.

## 2. First principles

In lesson 13 you learned the most important rule of the event loop: **it cannot interrupt a job.** The job must give the turn back itself, and it
does that at an `await`.

All `async def` functions of your app share **one** event loop. So they share one line of work. If one of them never gives the turn back, all others
stand still.

A call that keeps the turn while it waits is a **blocking call**.

```mermaid
sequenceDiagram
    participant S as Slow visitor
    participant L as Event loop
    participant Q as Quick visitor
    S->>L: GET /slow
    Note over L: time.sleep(2) keeps the turn
    Q->>L: GET /quick
    Note over Q: waits, although the job is tiny
    L->>S: answer after 2 seconds
    L->>Q: answer, also after about 2 seconds
```

**In the library:** one clerk phones a branch and stays on the line for two minutes. Behind the visitor stands a person who only wants to give back a
pen.

**Where this picture stops being accurate:** the clerk could wave to the next person while the phone rings. A blocked event loop cannot do even that.

## 3. Make it work

[step1_works.py](step1_works.py) has a slow page that waits politely, and a quick page:

```python
@app.get("/slow")
async def slow() -> dict[str, str]:
    """Wait two seconds, as if another service were slow."""
    await asyncio.sleep(2)
    return {"message": "At last"}
```

```bash
uv run uvicorn lessons.lesson_19_blocking.step1_works:app --reload
```

You have only two seconds, so prepare first. Open two browser tabs. Type http://127.0.0.1:8000/slow in the first and http://127.0.0.1:8000/quick in the
second, without pressing Enter. Now press Enter in the first tab, change to the second, and press Enter there at once.

The quick page appears at once, while the slow one is still loading.

Do not test with `/slow` in both tabs. Some browsers hold back a second request for the same address, and then even a good app looks frozen.

Press Ctrl+C to stop the server.

## 4. Make it break

[step2_breaks.py](step2_breaks.py) differs in one line:

```python
time.sleep(2)
```

```bash
uv run uvicorn lessons.lesson_19_blocking.step2_breaks:app --reload
```

Do the same with the two tabs. This time the quick page waits until the slow one is ready.

**Nothing looks wrong.** There is no error. The status is 200. Each page alone works perfectly. You notice it only when two people visit at the same
moment, and a single developer rarely does.

### Who does this in real life?

Nobody writes `time.sleep` in a real page. But many normal tools block in the same way:

- `urlopen(address)`, a tool from Python's `urllib.request` package. It sends a `GET` and waits for the answer from the network
- reading a large file with `path.open()`
- most older tools for databases
- a long calculation, which does not wait but also keeps the turn

A simple test: **if the call takes time and has no `await`, it blocks.**

But an `await` in front is no promise. If the function behind it blocks inside, everybody still freezes.

### Let Python find it

Python can warn you. Stop the server with Ctrl+C, and start it like this:

```bash
PYTHONASYNCIODEBUG=1 uv run uvicorn lessons.lesson_19_blocking.step2_breaks:app
```

`PYTHONASYNCIODEBUG=1` is an environment variable, as in lesson 12. Visit http://127.0.0.1:8000/slow, and look at the terminal. A long line appears. It
begins with `Executing` and ends with:

```text
took 2.005 seconds
```

Your number will be slightly different. This line does not name your page. Look at the line directly above it: `GET /slow`.

Python now reports every job that keeps the turn for more than a tenth of a second. Use this only while you develop, because it makes the app
slower.

Press Ctrl+C to stop the server.

## 5. Make it right

The best repair is a tool that supports `await`. Often there is none, or you may not change it. [step3_better.py](step3_better.py) shows two ways to live
with a blocking tool:

```python
def ask_old_service() -> str:
    """A tool that we cannot change. It blocks for two seconds."""
    time.sleep(2)
    return "At last"
```

**First way: a normal `def`.** As you saw in lesson 14, FastAPI runs it in a helper thread. The event loop stays free:

```python
@app.get("/slow")
def slow() -> dict[str, str]:
    """First way: a normal def. FastAPI uses a helper thread."""
    return {"message": ask_old_service()}
```

**Second way: hand over only the blocking part.** Use this if the function also needs `await` for something else:

```python
@app.get("/slow-mixed")
async def slow_mixed() -> dict[str, str]:
    """Second way: async def, and only the blocking part goes to a thread."""
    answer = await run_in_threadpool(ask_old_service)
    return {"message": answer}
```

`run_in_threadpool` comes from `fastapi.concurrency`. Notice `ask_old_service` **without** brackets: we hand over the function, and the helper thread
calls it. With brackets, we would call it ourselves. That freezes everybody again, and then fails, because its
answer is not a function.

```bash
uv run uvicorn lessons.lesson_19_blocking.step3_better:app --reload
```

Try both slow pages with the two tabs. The quick page always appears at once. Press Ctrl+C to stop the server.

**Why it works:** the blocking call still blocks, but it blocks a helper thread, not the one line that everybody shares.

For a long **calculation**, a helper thread prevents the full freeze, but the others still get slower. Lesson 20 explains why, and what to do.

**It is not free.** There is only a limited number of helper threads. Lesson 20 shows what happens when they are all busy.

## 6. Make it fast

[measure.py](measure.py) starts a real server, makes one slow request, and sends twenty quick ones beside it:

```bash
uv run python lessons/lesson_19_blocking/measure.py
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4), the quick requests took:

| How the slow page waits | Middle time of `/quick` | Longest time of `/quick` |
|---|---|---|
| `async def`, polite wait | 2.6 ms | 3.3 ms |
| `async def`, **blocking** | 2.5 ms | **1,806.3 ms** |
| `def`, blocking | 2.5 ms | 3.4 ms |
| `async def`, thread for the blocking part | 2.6 ms | 3.4 ms |

`/quick` itself is the same `async def` every time. The freeze lasts 2 seconds, but the program sends its first quick request 0.2 seconds after the slow one.
So about 1.8 seconds are left.

Look at the second row. **The middle value looks perfect.** The program sends the quick requests one after another. The first one is caught in the freeze,
and the other nineteen come after it.

So a middle value can hide a disaster. Always look at the slowest answers too. Lesson 77 returns to this.

In lesson 14, `def` cost about one and a half milliseconds more. Here, the wrong `async def` cost 1,800. Now you see why the advice was: do not change your
functions because of that table.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A tool that supports `await` | You may need a new package | When only one rare page needs it |
| A normal `def` | A trip to a helper thread, and there are not many of them | When very many visitors wait at the same time |
| `run_in_threadpool` for one part | You must notice every blocking call yourself | When the function has no `await` at all. A normal `def` is simpler |

**A safe habit:** write `def`. Write `async def` only if you use `await` inside, and if nothing inside blocks.

## What changed in the Smart Library

Nothing. All its functions are normal `def`, so it already follows the safe habit.

## Remember

- All `async def` functions share one line of work.
- A call that takes time and has no `await` blocks everybody.
- One freeze looks like slowness in innocent pages.
- Look at the slowest answers, not only at the middle.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/async.md`, about `def` and the thread pool
- `reference/fastapi/fastapi/routing.py`: a normal `def` goes through `run_in_threadpool`
- Python's documentation about [asyncio's debug mode](https://docs.python.org/3/library/asyncio-dev.html)
- All numbers came from real runs. In a second run of [measure.py](measure.py), the longest times were 13.0, 1,806.6, 4.5 and 3.5 ms.
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
