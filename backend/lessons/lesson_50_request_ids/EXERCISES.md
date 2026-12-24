# Lesson 50: Exercises

## Easy

1. Why do we also send the number to the visitor?
2. A visitor sends `X-Request-ID: 1`. What does our middleware do?
3. A middleware should add one header to every answer, and runs for each of a million requests a day. Which style?

## Medium: only the slow visits

In `my_slow.py` in this folder, write a pure ASGI class `ReportSlow` with `__init__(self, app, limit: float)`. It writes a warning for each request that needs more than `limit` seconds, and nothing for the others. Requests that crash are reported too, if they were slow.

Options are given like this: `app.add_middleware(ReportSlow, limit=0.05)`.

Test it in `test_my_slow.py` with a quick route, a slow one (`await asyncio.sleep(0.1)`), and a slow one that crashes.

```bash
uv run pytest lessons/lesson_50_request_ids/test_my_slow.py
```

## Hard: do the numbers get mixed up?

Prove that the `ContextVar` keeps two simultaneous requests apart. In `test_my_numbers.py`:

1. Make an app with `RequestFacts` from `step3_better.py`, and a normal `def` route. It waits 0.1 seconds, and then returns `request_id.get()`.
2. Send ten requests at the same moment, each with its own number. Use a `ThreadPoolExecutor`.
3. Each answer must be the number that was sent.

Then replace the `ContextVar` by a normal global variable, and look what happens. How many are wrong?

## Quiz

1. What is log injection?
2. Why was the crash missing in step 2?
3. Why does pure middleware need its own `send`?
4. What is special about a `ContextVar`?
5. How much did ten empty layers in the simple style cost?
