# Lesson 13: Waiting vs working: async basics

After this lesson you can explain `async`, `await` and the event loop, and say when they help and when they do not.

## 1. The problem

A visitor asks for a book. You phone three other branches to ask if they have it. Each branch needs half a minute to look.

You could phone the first, stay on the line, then phone the second, and then the third. That takes a minute and a half, and
you did almost nothing in that time. You only waited.

Programs have the same problem. A web app waits for databases, for files, and for other services. While it waits, it could
help somebody else.

## 2. First principles

A program spends its time in two ways:

- **Working:** the processor is busy, for example adding numbers. The processor is the part of the computer that calculates.
- **Waiting:** the processor has nothing to do, because the answer comes from somewhere else.

One person cannot do two pieces of **work** at the same moment. But one person can **wait** for many things at once.

To use this, a function must be able to say: "I am waiting now. Somebody else may have the turn." You saw something similar
in lesson 5. A generator pauses at `yield` and continues later from the same place.

Four new words:

- `async def` makes a function that can pause.
- `await` means "wait for this. If it is not ready yet, let others have a turn".
- Calling an `async def` function gives you a **coroutine**. It is a job that has not started yet.
- The **event loop** is the part of Python that gives out the turns. It runs one job until that job waits, and then runs
  another one that is ready.

```mermaid
sequenceDiagram
    participant L as Event loop
    participant N as Ask North
    participant S as Ask South
    L->>N: your turn
    N->>L: I am waiting
    L->>S: your turn
    S->>L: I am waiting
    Note over L: both waits pass at the same time
    L->>N: your answer is here, continue
    L->>S: your answer is here, continue
```

**In the library:** one clerk serves the whole hall. While a visitor fills in a form, the clerk helps the next one.

**Where this picture stops being accurate:** a clerk sees that somebody else needs help and can interrupt. The event loop
**cannot interrupt** a job. The job itself must give the turn back.

## 3. Make it work

From [step1_works.py](step1_works.py):

```python
async def ask_branch(name: str) -> str:
    """Pretend to ask another branch. The answer takes half a second."""
    print(f"  ask {name}")
    await asyncio.sleep(0.5)
    print(f"  answer from {name}")
    return f"{name}: 2 copies"
```

`asyncio` is Python's own package for this. `asyncio.sleep(0.5)` waits half a second, and lets others have a turn. We use it to
**pretend** that we ask over a network.

One way to ask three branches is in turn:

```python
north = await ask_branch("North")
south = await ask_branch("South")
west = await ask_branch("West")
```

The other way is `asyncio.gather(...)`. It starts several jobs together, and waits until all are ready. Inside `gather`, there is
no `await` before each job. We hand over jobs that have not started, and `gather` starts them. The one `await` in front waits for
all of them:

```python
return await asyncio.gather(
    ask_branch("North"),
    ask_branch("South"),
    ask_branch("West"),
)
```

Two rules:

- You can write `await` only inside an `async def` function.
- So the first one must be started in a different way: `asyncio.run(main())`. It starts the event loop, runs `main`, and stops
  the loop.

The program also measures time:

```python
start = time.perf_counter()
await ask_in_turn()
print(f"  {time.perf_counter() - start:.1f} seconds")
```

`time.perf_counter()` reads a stopwatch, in seconds. We read it before and after, and subtract. `:.1f` shows one digit after the
point.

```bash
uv run python lessons/lesson_13_async_basics/step1_works.py
```

```text
In turn:
  ask North
  answer from North
  ask South
  answer from South
  ask West
  answer from West
  1.5 seconds
Together:
  ask North
  ask South
  ask West
  answer from North
  answer from South
  answer from West
  0.5 seconds
['North: 2 copies', 'South: 2 copies', 'West: 2 copies']
```

Look at the order. In the second part, all three questions go out before the first answer comes back.

**Notice:** `await` alone did not save any time. The first part uses `await` too, and takes 1.5 seconds. We save time only when
several waits happen **together**.

The answers come back in the order in which we wrote the jobs, even if another one finishes first.

## 4. Make it break

```bash
uv run python lessons/lesson_13_async_basics/step2_breaks.py
```

[step2_breaks.py](step2_breaks.py) shows three mistakes.

**Mistake 1: no `await`.**

```python
answer = ask_branch("North")
print("Without await:", answer)
```

```text
Without await: <coroutine object ask_branch at 0x770f10614d40>
```

(The last number is different every time.) The function never ran. We hold the job, not the answer. When the program ends, Python
throws the unused job away, and warns you:

```text
RuntimeWarning: coroutine 'ask_branch' was never awaited
```

You can ignore the lines around it, about `events.py` and `tracemalloc`.

**Mistake 2: a wait that freezes everything.** `time.sleep(0.5)` also waits half a second, but it does **not** give the turn
back. Even with `gather`:

```text
Three waits that freeze: 1.5 seconds
```

In a web app, this freezes every visitor. Lesson 19 measures it.

**Mistake 3: hoping that work gets faster.** Here each job adds five million numbers:

```text
Three counts take 3.1 times as long as one
```

There is no waiting here, so there is nothing to share. `async` does not make work faster.

## 5. Make it right

`gather` has two gaps. If one branch never answers, we wait forever. And if one job fails, the others keep running with nobody
looking after them. [step3_better.py](step3_better.py) closes both.

### A time limit for each branch

```python
async def ask_with_limit(name: str, seconds: float) -> str:
    """Ask one branch, but stop waiting after the limit."""
    try:
        async with asyncio.timeout(seconds):
            return await ask_branch(name)
    except TimeoutError:
        return f"{name}: no answer"
```

`async with` is the `with` of lesson 5, for things that may wait while they start or finish. `asyncio.timeout` stops the job
inside when the time is over, and raises a `TimeoutError`. We catch it, so one slow branch does not spoil the other answers.

It can stop a job only while that job is **waiting** at an `await`. It cannot stop `time.sleep`, or a long calculation.

### A group that leaves nothing behind

```python
async with asyncio.TaskGroup() as group:
    tasks = [group.create_task(ask_with_limit(name, seconds)) for name in names]
return [task.result() for task in tasks]
```

- A coroutine has not started. A **task** is a job that has been handed to the event loop. `group.create_task(...)` hands it over,
  and gives you the task.
- `[work(name) for name in names]` makes a list with one item for each name. It is a short form of a `for` loop that uses
  `.append(...)` each time.
- The block does not end until **every** task has ended. After it, `task.result()` gives each answer.
- If one task fails with an error that nobody caught, the group stops the others. Then it raises an `ExceptionGroup`: a parcel with
  the error inside. A normal `except ValueError` does not catch a parcel. So we catch errors inside each job.

```bash
uv run python lessons/lesson_13_async_basics/step3_better.py
```

```text
North: 2 copies
South: 2 copies
West: no answer
0.5 seconds
```

West needs a whole minute today. We stop waiting after half a second, and still show the two good answers.

**Why it works:** every wait has a limit, and every job has an owner that waits for it to end.

## 6. Make it fast

[measure.py](measure.py) waits 10 milliseconds, many times:

```bash
uv run python lessons/lesson_13_async_basics/measure.py
```

On our computer (6 cores, 14 GB of memory, Python 3.14.4), the middle of 5 rounds was:

| Number of waits | In turn | Together |
|---|---|---|
| 1 | 10.3 ms | 10.4 ms |
| 10 | 102.6 ms | 10.8 ms |
| 100 | 1,029.3 ms | 13.6 ms |
| 1,000 | not measured, it needs about 10 seconds | 35.4 ms |

- One wait does not get faster. There is nothing to share.
- A thousand waits together take 35 milliseconds, not 10. Giving out the turns is work too.

These are pretend waits. A real service may refuse a thousand questions at once. Being able to ask that fast does not mean that
you should.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| `async def` | One frozen job freezes all. The tools you use inside must support `await` | For work without waiting. A normal `def` is simpler |
| `asyncio.gather` | Failures can leave jobs running | When jobs may fail. Use a `TaskGroup` |
| `TaskGroup` | One uncaught error stops the whole group | When every answer counts on its own. Then catch errors inside each job, as we did |
| A time limit | Sometimes you give up on an answer that was nearly ready | Never leave a wait without any limit. Choose the length with care |

## What changed in the Smart Library

Nothing. The app keeps everything in memory, so it has nothing to wait for. When a database arrives in Part C, there will be real
waiting. Until then, our normal `def` functions are fine: FastAPI runs them so that they do not freeze the others. Lessons 14 and
20 show how.

## Remember

- Async helps with waiting, not with working.
- `await` lets others have a turn, if there is really something to wait for.
- One `await` after another is still slow. Start the waits together.
- Give every wait a limit.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- `reference/fastapi/docs/en/docs/async.md`, about waiting, working, and normal `def` functions
- Python's documentation of [`asyncio` tasks](https://docs.python.org/3/library/asyncio-task.html), for `gather`, `timeout` and
  `TaskGroup`
- All answers and numbers came from real runs. A second run of [measure.py](measure.py) gave 10.5, 10.7, 13.6 and 35.0 ms for
  "together".
- [test_lesson.py](test_lesson.py) checks the behaviour. You do not need to read it yet.
