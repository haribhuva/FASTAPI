# Lesson 71: Exercises

## Easy: read a profile

```text
   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.001    0.001    1.981    1.981 report.py:5(make_report)
      400    1.900    0.005    1.900    0.005 {method 'execute' of 'sqlite3.Connection' objects}
      400    0.080    0.000    0.080    0.000 report.py:20(make_line)
```

1. Which function needs the most time itself?
2. Why does `make_report` have a small `tottime` and a large `cumtime`?
3. Which number tells you what is really wrong here? (Think of lesson 33.)
4. Somebody makes `make_line` twice as fast. How much is saved?

## Medium: find it yourself

Put this into `my_search.py`:

```python
def find_doubles(titles: list[str]) -> list[str]:
    """Titles that appear more than once, each one named once."""
    doubles = []
    for title in titles:
        if titles.count(title) > 1 and title not in doubles:
            doubles.append(title)
    return doubles
```

1. Measure it with `timeit`, with 1,000 and with 2,000 titles. How much longer do twice as many titles take?
2. Find the slow part with `cProfile`.
3. Write `find_doubles_fast` in the same file. It gives the same answer, in the same order. Prove it with a test in `test_my_search.py`.

## Hard: how much can the app carry?

In `my_steps.py`, write a function `most_visitors(visit, limit_ms: float) -> int`. It uses `load_test` from `library.py` with 1, 2, 4, 8, ... visitors, up to 64. It returns the largest number at which p99 is still within the limit, or 0.

Try it with a `visit` that lets only four visitors in at once, and needs 10 ms. (`threading.Semaphore(4)` does that. See `measure.py` in lesson 70.)

## Quiz

1. What does a profiler tell you, and what does a load test tell you?
2. A part needs 5% of the time. How much can you save there at most?
3. Why do we run the report twenty times in the profiler?
4. The profiler says that Python does almost nothing, but the page needs a second. Where do you look next?
5. Why must you never run a load test against the server of somebody else?
