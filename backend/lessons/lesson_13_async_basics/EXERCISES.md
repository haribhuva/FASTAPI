# Lesson 13: Exercises

## Easy: waiting or working?

For each job, write "waiting" or "working". Would async help if there were many of them?

1. Asking a weather service for tomorrow's temperature
2. Making a photo smaller
3. Waiting for a database to answer
4. Finding the longest title in a list of a million books
5. Waiting for a visitor's slow phone to send its data

## Medium: guess first, then run

Write down how long each of these takes. Then put them in `my_waits.py` in this folder and measure them, as step 1 does.
The file starts with `import asyncio` and `import time`.

```python
async def a() -> None:
    await asyncio.sleep(0.2)
    await asyncio.sleep(0.3)


async def b() -> None:
    await asyncio.gather(asyncio.sleep(0.2), asyncio.sleep(0.3))


async def c() -> None:
    await asyncio.gather(a(), b())
```

## Hard: the first answer wins

A visitor wants a book quickly. Any branch will do. `asyncio.as_completed(jobs)` takes a list of jobs, and gives them back in the
order in which they **finish**:

```python
for next_ready in asyncio.as_completed(jobs):
    answer = await next_ready
```

In `my_race.py`, write `async def first_branch(seconds: dict[str, float]) -> str`. It gets how long each branch needs, such as
`{"North": 0.3, "South": 0.1}`, and returns the name of the branch that answers first.

Hints:

- Your file needs a function `ask(name, wait)` that waits, prints that the branch has finished, and returns the name.
- Make an empty list called `jobs`, and use `jobs.append(ask(name, wait))`. There is no `await` here, because the jobs start later.
- Inside a loop, `return` ends the whole function at once.
- `for name, wait in seconds.items():` gives you each label with its value.

Run it from an `async def main()`. After `first_branch` has returned, add `await asyncio.sleep(0.5)`. Watch the terminal: what do
the slower branches do after your function returns?

## Quiz

1. What is the difference between waiting and working?
2. What do you get if you call an `async def` function without `await`?
3. Why does `time.sleep` freeze other jobs, when `asyncio.sleep` does not?
4. Three `await` lines, one after another, wait one second each. How long do they take together?
5. Who can take the turn away from a job that is busy adding numbers?
