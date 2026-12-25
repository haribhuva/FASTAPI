# Lesson 74: Exercises

## Easy: ask again, or not?

1. `GET /books` gets no answer within two seconds.
2. `POST /loans` without an `Idempotency-Key` gets no answer.
3. `POST /loans` with an `Idempotency-Key` gets no answer.
4. The answer is 422.
5. The answer is 503 with `Retry-After: 5`, and our visitor waits at most 3 seconds.

## Medium: listen to Retry-After

In `my_wait.py`, write a function `next_wait(planned: float, retry_after: str | None) -> float`:

- Without the header, take the planned time.
- With the header, never come earlier than it says. But add a chance of up to one second.
- The header may also be nonsense, such as `"soon"`. Then take the planned time.
- Whatever it says, never wait longer than 60 seconds.

Why do we add chance, although the server has told us a time? Write four tests in `test_my_wait.py`.

## Hard: a budget for new tries

In a large trouble, even polite tries are too many. In `my_budget.py`, write a class `RetryBudget`:

- Each normal request puts 0.1 of a token into the box. The box holds at most 10, and is full at the beginning.
- Each new try costs one token. If there is less than one, there is no new try.

So in the long run, about one in ten requests can be a repetition.

Methods: `request()`, and `may_retry() -> bool`. Test: after 100 normal requests, how many of 50 new tries are allowed? And how many after 1,000 more requests?

## Quiz

1. Why is no answer worse than an error?
2. What is backoff, and what is jitter?
3. In our table, doubling alone did not help. Why?
4. Why does "no answer" not mean that nothing happened?
5. Three services in a row each ask up to three times. How many questions can reach the last one?
