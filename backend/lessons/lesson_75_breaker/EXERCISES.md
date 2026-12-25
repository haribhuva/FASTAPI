# Lesson 75: Exercises

## Easy: what does the page show?

The helper does not answer. What would you show instead?

1. The covers of the books come from another service.
2. A service calculates "readers of this book also liked...".
3. A service checks whether a member is still allowed to borrow.
4. A service sends an email after each loan.

## Medium: tell the operator

In `my_fuse.py`, write a class `TellingBreaker(Breaker)` with a method `state() -> str`. It returns `"closed"`, `"open"` or `"half-open"`. It must not change anything: whoever only looks must not use up the one try.

Test all three states with a clock that you move yourself. (See `Clock` in `app/test_breaker.py`.)

## Hard: a rest that grows

If the helper is away for an hour, a try every 10 seconds is much. In `my_patient.py`, write a class `PatientBreaker(Breaker)`. Each failed try after a rest doubles the next rest, up to `longest`. A success sets it back.

Hint: inside of your own `failed`, `super().failed()` calls the `failed` of the class above, so you need not copy it.

With `rest=10` and `longest=60`, the rests should be 10, 20, 40, 60, 60, ... Test it.

## Quiz

1. How is a breaker different from a time limit?
2. Why may only one visitor try after the rest?
3. What is the difference between SIGTERM and SIGKILL?
4. Why must `--timeout-graceful-shutdown` be shorter than the time that Docker waits?
5. Why does our database have no breaker?
