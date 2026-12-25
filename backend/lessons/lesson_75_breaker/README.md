# Lesson 75: Circuit breakers and graceful shutdown

After this lesson one broken helper cannot stop your whole app, and your app can stop without cutting anybody off.

## 1. The problem

**Monday.** The service for recommendations is broken. It does not say so. It says nothing. Each visitor waits until the time limit ends, and then sees the page without recommendations. After a few minutes, all helper threads are waiting for the broken service. Now even the opening hours do not load.

**Tuesday.** You start a new version of the app. In the moment when the old one stops, somebody is borrowing a book. They get an error, and do not know whether they have the book.

Both times, one small thing pulls others down with it.

## 2. First principles

### The fuse

In lesson 74, each visitor gave the helper another chance. But if it failed for the last hundred visitors, it will fail for the next one too. So: **remember it, and do not even ask.**

This works like a fuse in a house. If something is wrong, the fuse opens the circuit, and the rest of the house is safe. In software, it is called a **circuit breaker**. It has three states:

```mermaid
stateDiagram-v2
    direction LR
    Closed --> Open: 5 failures in a row
    Open --> HalfOpen: after a rest
    HalfOpen --> Closed: the try worked
    HalfOpen --> Open: the try failed
```

- **Closed**: everything flows. (This is the normal state. It sounds the wrong way round, but a closed circuit is one in which the current flows.)
- **Open**: nobody asks. The answer "we have no recommendations" comes at once.
- **Half-open**: after a rest, **one** visitor may try, for all others.

### The polite stop

The system stops a program with a **signal**. Two matter for us:

- **SIGTERM**: "Please finish." The program can still clear up.
- **SIGKILL**: "Now." The program is gone, in the middle of a sentence. It cannot do anything about it.

A **graceful shutdown** is a polite stop: take no new visitors, finish with those who are inside, clear up, go.

**In the library:** at closing time, the porter locks the entrance, but everybody at the counter is still served. SIGKILL is a power cut.

**Where this picture stops being accurate:** a porter can wait as long as necessary. The system waits only for some seconds after SIGTERM. Then it sends SIGKILL. With Docker, it is 10 seconds if you say nothing.

## 3. Make it work

[step1_works.py](step1_works.py) asks a silent helper, and has a time limit of 50 ms:

```bash
uv run python -m lessons.lesson_75_breaker.step1_works
```

```text
our own list
after 50 ms
```

One visitor hardly notices anything. The page works without the helper. This is called **graceful degradation**: a little worse, but not broken.

## 4. Make it break

```bash
uv run python -m lessons.lesson_75_breaker.step2_breaks
```

```text
100 visits: 5.0 s of waiting
questions to a helper that does not answer: 100
the app was killed during a visit: RemoteDisconnected
```

1. A hundred visits, a hundred times the same experience. Five seconds of waiting for nothing. And if the helper is trying to get up, we disturb it.
2. The app was killed with SIGKILL while somebody was waiting for `/slow`. The connection just broke off.

## 5. Make it right

### The breaker

It is short, and it is in the app: [app/breaker.py](../../app/breaker.py).

```python
def may_ask(self) -> bool:
    with self.lock:
        if self.failures < self.most_failures:
            return True
        now = self.clock()
        if now < self.rest_until:
            return False
        # This visitor tries it for all. The others still get a no.
        self.rest_until = now + self.rest
        return True
```

The last two lines are the half-open state. The visitor who comes first after the rest moves the end of the rest further, and asks. For everybody behind them, the fuse is still open.

And this happens after each failure:

```python
self.failures += 1
self.rest_until = self.clock() + self.rest
return self.failures == self.most_failures
```

It returns `True` only for the one failure that has opened the fuse. So we can write one line into the log, and not a thousand.

Each success sets the counter to 0. So only failures **in a row** count.

From [step3_better.py](step3_better.py):

```python
if not breaker.may_ask():
    return "our own list"
try:
    answer = helper.ask()
except TimeoutError:
    breaker.failed()
    return "our own list"
breaker.worked()
return answer
```

### The polite stop

Uvicorn can do it already. If it gets SIGTERM, or if you press Ctrl+C, it takes no new visitors, and waits for those who are inside. Then it runs the end of the lifespan (lesson 18), where our app closes its connections.

```bash
uv run python -m lessons.lesson_75_breaker.step3_better
```

```text
100 visits: 0.25 s of waiting
questions to a helper that does not answer: 5
the helper is well:     our own list
half a second later:    here is your answer
a polite stop: 200, and the app ended after 0.7 s
a new visitor: ConnectionRefusedError
```

Look at the third line. The helper is well again, but we do not know it yet. We notice it only after the rest.

And after SIGTERM, the visitor still got a 200. The app waited for them.

**What if a visit never ends?** Then the app would never end either. So give Uvicorn a limit in seconds: `--timeout-graceful-shutdown 8`. It must be **shorter** than the time that the system waits before SIGKILL, which is 10 seconds with Docker. We tried it with a limit of 0: the visitor got a 500.

## 6. Make it fast

40 visitors come again and again, and the helper says nothing:

```bash
uv run python -m lessons.lesson_75_breaker.measure
```

Our computer: 6 cores, 14 GB of memory, Python 3.14.4.

| | Visits each second | p99 | Questions to the broken helper |
|---|---|---|---|
| Only a time limit | 800 | 50.3 ms | 1,600 |
| With a breaker | **34,752** | **1.5 ms** | **42** |

800 is Little's law (lesson 70): 40 visitors ÷ 0.05 seconds. More was not possible, however quick the page is.

Why 42 questions, and not 5? 40 visitors came at the same moment, and asked before anybody knew of the trouble. One is the try after the rest. The last one came again at the beginning, before the fuse was open. In another run, there were 43.

## 7. Trade-offs

| Choice | What it costs | When not to use it |
|---|---|---|
| A breaker | Some visitors get the worse page, although the helper is well already | If there is no page without the helper. Then it only gives the error sooner, which can still be useful |
| Few failures until it opens | It opens for a small hiccup | If the helper often fails for single questions |
| A long rest | You notice late that the helper is well | If the helper matters very much |
| A long time for the polite stop | A new version takes longer | If all visits are short |

**Our database has no breaker.** Without the database, the library can do nothing at all. There, the limits from lesson 46 and an honest 503 are enough.

Count only failures that mean "the helper is not well". A 404 is a good answer.

**Work after the answer** (`BackgroundTasks`, lesson 23) is also part of a visit. If it takes longer than the limit, it is lost. Lesson 83 solves this.

## What changed in the Smart Library

- [app/breaker.py](../../app/breaker.py) is new. [app/cache.py](../../app/cache.py) uses it: if Redis fails five times in a row, the app does not ask it for 10 seconds. Then it writes one line `ERROR Redis does not answer`, and not thousands.
- So a silent Redis no longer costs each visitor 0.2 seconds or more.
- The limit for the polite stop comes in lesson 78, where the app gets its own box.

## Remember

- If it has just failed a hundred times, do not ask a hundred and first time.
- After a rest, **one** tries for all.
- Think of a page that works without each helper.
- SIGTERM asks, SIGKILL cuts.
- Take nobody new, finish with those inside, clear up, go.

Now try the [exercises](EXERCISES.md).

## Sources and checks

- [Martin Fowler: CircuitBreaker](https://martinfowler.com/bliki/CircuitBreaker.html)
- [Uvicorn: Settings](https://www.uvicorn.org/settings/), about `--timeout-graceful-shutdown`
- [Docker: docker container stop](https://docs.docker.com/reference/cli/docker/container/stop/), about SIGTERM, SIGKILL and the 10 seconds
- [test_lesson.py](test_lesson.py) starts and stops a real app. [app/test_breaker.py](../../app/test_breaker.py) checks the breaker.
