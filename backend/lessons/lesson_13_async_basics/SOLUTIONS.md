# Lesson 13: Solutions

## Easy

1. Waiting. Async helps.
2. Working. Async does not help.
3. Waiting. Async helps.
4. Working. Async does not help.
5. Waiting. Async helps. A web server does this all day.

## Medium

```python
import asyncio
import time


async def a() -> None:
    await asyncio.sleep(0.2)
    await asyncio.sleep(0.3)


async def b() -> None:
    await asyncio.gather(asyncio.sleep(0.2), asyncio.sleep(0.3))


async def c() -> None:
    await asyncio.gather(a(), b())


async def main() -> None:
    start = time.perf_counter()
    await a()
    print(f"a: {time.perf_counter() - start:.1f} seconds")

    start = time.perf_counter()
    await b()
    print(f"b: {time.perf_counter() - start:.1f} seconds")

    start = time.perf_counter()
    await c()
    print(f"c: {time.perf_counter() - start:.1f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
```

```text
a: 0.5 seconds
b: 0.3 seconds
c: 0.5 seconds
```

`a` waits in turn, so the times add up. `b` waits together, so only the longest counts. `c` runs both together, so it takes as long
as the slower one, `a`.

## Hard

```python
import asyncio


async def ask(name: str, wait: float) -> str:
    await asyncio.sleep(wait)
    print(f"{name} has finished")
    return name


async def first_branch(seconds: dict[str, float]) -> str:
    jobs = []
    for name, wait in seconds.items():
        jobs.append(ask(name, wait))
    for next_ready in asyncio.as_completed(jobs):
        return await next_ready
    raise ValueError("there are no branches to ask")


async def main() -> None:
    print("The first is", await first_branch({"North": 0.3, "South": 0.1}))
    await asyncio.sleep(0.5)


if __name__ == "__main__":
    asyncio.run(main())
```

```text
South has finished
The first is South
North has finished
```

The last line of `first_branch` is reached only if the dictionary is empty.

The slower branch is **not** stopped when your function returns. It keeps running until it finishes, or until the event loop stops.
In a web app, the loop runs for months, so forgotten jobs can pile up. That is why a `TaskGroup`, which never leaves a job behind, is
the better habit.

## Quiz

1. When working, the processor is busy. When waiting, the answer comes from somewhere else and the processor is free.
2. A coroutine: a job that has not started.
3. `time.sleep` does not give the turn back to the event loop. `await asyncio.sleep` does.
4. Three seconds. They wait in turn.
5. Nobody in the event loop. The job must give the turn back itself.
