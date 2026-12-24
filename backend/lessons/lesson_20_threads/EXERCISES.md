# Lesson 20: Exercises

## Easy: choose the tool

For each job, choose `async def`, a normal `def`, or another process.

1. Ask the weather service, with a tool that supports `await`
2. Ask an old database tool that has no `await`
3. Make a hundred photos smaller
4. Return the text "Welcome"

## Medium: predict, then measure

There are 40 threads, and each visitor waits half a second.

1. How long do 200 visitors need? Write down your guess.
2. How long do 200 visitors need with 100 threads?

Copy [step1_works.py](step1_works.py) to `my_threads.py`, in this folder, and check both.

3. Now replace `time.sleep(0.5)` with `sum(range(20_000_000))`, which is work. At the end of the file, call only
   `ask_with_threads(8, threads=1)` and `ask_with_threads(8, threads=8)`. Each may need about ten seconds. What do you see, and why?

## Hard: ten visitors, one copy

In `my_race.py`, write a class `Shelf`:

- `Shelf(copies=1)` starts with a number of copies.
- `take() -> bool` returns `True` if a copy was left, and takes it away. Otherwise it returns `False`. Put `time.sleep(0.01)` between looking and taking.

Write this function too, which lets ten threads take a copy at the same moment:

```python
def try_ten_times(shelf: Shelf) -> int:
    with ThreadPoolExecutor(max_workers=10) as pool:
        futures = [pool.submit(shelf.take) for _ in range(10)]
        return sum(future.result() for future in futures)
```

`for _ in range(10)` repeats something ten times. `_` is the usual name for a value that we do not need. `sum(...)` adds all the results. `True` counts as 1 and `False` as
0, so it tells you how many got a copy.

First run it without a lock, and write down the number. Then add a lock, which each shelf makes in `__init__`. Write a test that proves that exactly one visitor gets
the copy.

## Quiz

1. Why did `/quick` become slow, although nothing blocked the event loop?
2. Why do four threads not make four calculations faster?
3. What is a race condition?
4. What does a lock promise? What does it not promise if the app runs twice?
5. Ten visitors may ask the slow service at once. Who pays for this limit?
