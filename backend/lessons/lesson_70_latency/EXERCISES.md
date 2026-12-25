# Lesson 70: Exercises

## Easy: calculate it by hand

Ten visitors waited so long, in milliseconds:

```text
30  20  900  25  20  35  20  25  30  40
```

1. What is p50?
2. What is p90?
3. What is the average? How many visitors waited longer than that?

Then check your answers with `percentile` from `step1_works.py`.

## Medium: is the goal reached?

In `my_goal.py`, write a function `reached(times: list[float], percent: float, limit: float) -> bool`. It says whether so many percent of all visitors waited at most `limit` milliseconds.

If there are fewer than 100 times, raise a `ValueError`. With so few, chance decides.

Write three tests in `test_my_goal.py`, and run them:

```bash
uv run pytest lessons/lesson_70_latency/test_my_goal.py
```

## Hard: one page, many requests

One page of the library sends 20 requests. Each single request is slow with a chance of 1 in 100.

1. How many of 100 visitors meet at least one slow request? First guess.
2. In `my_page.py`, write a function `slow_pages(requests: int, chance: float, visits: int = 100_000) -> float`. It plays many visits with `random`, and returns the part of them that had at least one slow request.
3. There is a formula for this too. Find it, and compare.

## Quiz

1. What is the difference between latency and throughput?
2. The p50 is 20 ms, and the average is 60 ms. What does that tell you?
3. Two servers have a p99 of 100 ms and 300 ms. What is the p99 of both together?
4. A test waits for each answer before it sends the next request. What does it not see?
5. A full server gets twice as many visitors. What happens to throughput, and what to latency?
