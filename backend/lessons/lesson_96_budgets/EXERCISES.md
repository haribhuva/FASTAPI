# Lesson 96: Exercises

## Easy: may all members share this answer?

1. "Which book is about a whale?"
2. "When is my book due?"
3. The summary of all reviews of a book.
4. "Which book fits me?", with the list of what I have read.

## Medium: warn before it is too late

At 80% of the budget for all, the team should get a warning, but only **once** a day. In `my_alarm.py`, write a class `Alarm(most: int)` with `note(day: date, spent: int) -> bool`. It returns `True` exactly once for each day, when 80% are reached.

## Hard: a crowd with the same question

A teacher writes the same question on the board. Thirty pupils ask it in the same second. The memory is still empty, so the model is asked thirty times (lesson 73).

In `my_crowd.py`, write `ask_once(key: str, ask: Callable[[], str]) -> str`. If somebody is already asking the same thing, the others wait for this answer. Test it with 30 threads. If `ask` fails, everybody gets the error, and the next one may try again.

A hint: `Future` from `concurrent.futures` (lesson 20) is like a ticket for an answer that comes later. You can also make one yourself: `ticket = Future()`. The first one calls `ticket.set_result(answer)` or `ticket.set_exception(error)`. The others call `ticket.result()` and wait.

What does this not solve if the app runs three times?

## Quiz

1. Why is "look first, pay later" not enough?
2. Why is there a limit for all, and not only one for each member?
3. What is on the bill if a stream broke off?
4. Why must our summary job not fail if the answer is unusable?
5. Why does the name of the model belong in the key?
