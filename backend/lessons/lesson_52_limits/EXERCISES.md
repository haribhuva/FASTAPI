# Lesson 52: Exercises

## Easy: calculate

A bucket has the size 20, and gets 2 tokens each second.

1. How many requests can a new visitor send at once?
2. The bucket is empty. After how many seconds is it full again?
3. How many requests are possible in the first minute, at most?
4. A visitor sends one request each second, for ever. Do they ever get a 429?

## Medium: dear requests cost more

A search costs the server more than a look at one book. In `my_buckets.py` in this folder, write a class `CostlyBuckets(Buckets)` with a method `take(visitor, tokens) -> float`. It takes several tokens at once, and returns the missing seconds, or 0.

What must happen if somebody asks for more tokens than fit into the bucket? Decide, and test it.

```bash
uv run pytest lessons/lesson_52_limits/test_my_buckets.py
```

## Hard: not more than three at the same time

A limit for each second does not help against slow requests: 60 reports, each with a length of one minute, all run together. In `my_seats.py`, write a pure ASGI middleware `Seats(app, most: int)`. At most `most` requests of one address may be **inside** at the same moment. The next one gets a 429.

1. The seat must become free again, even if the request crashes.
2. The dictionary must not keep visitors who have left.

Test it with a route that waits 0.2 seconds, and with a `ThreadPoolExecutor`.

Must the counter be protected by a `Lock`? Think about where a middleware runs.

## Quiz

1. How can ten requests get through a limit of five in a minute?
2. Why must we not simply believe `X-Forwarded-For`?
3. Why is the header `Content-Length` not enough?
4. What do 413 and 429 mean?
5. What goes wrong with counting in memory if the app runs four times?
