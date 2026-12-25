# Lesson 73: Exercises

## Easy: which header?

Choose `public, max-age=...`, `private, max-age=...` or `no-store`:

1. The logo of the library.
2. `GET /me`.
3. The list of the best books.
4. A page with "Hello Asha", and her favourite colours.

## Medium: take away the second look

Copy `best_books` from `step3_better.py` into `my_lock.py`. Delete the second look inside of the lock.

1. First guess: how many questions, and how long is the longest wait, with 10 visitors?
2. Then measure it with `crowd(..., visitors=10)`.
3. Explain the result.

## Hard: old, but quick

Often an answer that is a little old is better than waiting. In `my_stale.py`, write a class `FreshEnough`:

- `get(make)` returns the answer.
- If the answer is younger than `fresh` seconds, return it.
- If it is older, **one** visitor makes a new one. All others get the **old** answer at once.
- If there is no answer at all yet, everybody must wait for the first one.

Hint: `lock.acquire(blocking=False)` returns `False` at once if somebody else has the lock.

Test: with 10 visitors and an old answer, `make` is called once, and at least 9 visitors did not wait.

## Quiz

1. What is a cache stampede?
2. Why must one look again after getting the lock?
3. What does 304 mean?
4. What can go wrong with `public`?
5. You sent a wrong page with `max-age=86400`. How do you take it back?
