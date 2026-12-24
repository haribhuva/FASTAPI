# Lesson 49: Exercises

## Easy: middleware or dependency?

1. Every answer gets a header with the version of the app.
2. Only the member who borrowed a book may extend the loan.
3. Requests with a body larger than 1 MB are refused.
4. A route needs the current member.

## Medium: a switch for "only reading"

During a repair of the database, visitors may read, but not change anything. In `my_switch.py` in this folder, write a function `make_app()` that returns an app with:

- `app.state.read_only`, which is `False` at the beginning
- a middleware. While the switch is on, only `GET`, `HEAD` and `OPTIONS` get in. All others get a 503 with a header `Retry-After: 600`
- a `GET /books` and a `POST /books`, which may do almost nothing

Test both positions of the switch in `test_my_switch.py`.

```bash
uv run pytest lessons/lesson_49_middleware/test_my_switch.py
```

## Hard: predict the order

An app has two middlewares (`inner` is added first, `outer` second), one dependency with `yield`, one route, and one background task (lesson 23). Each writes a word into a list: before, and where possible, after.

1. First write down the order that you expect.
2. Then build it in `my_order.py`, and print the list.
3. What surprised you? Explain it.

## Quiz

1. Why does a dependency not help with a 404 for an unknown address?
2. Which layer is the outermost: the one added first, or last?
3. Why did the `HTTPException` in the middleware become a 500?
4. Why is a guard dangerous if it looks at the text of the path?
5. What happens if a middleware never calls `call_next`?
