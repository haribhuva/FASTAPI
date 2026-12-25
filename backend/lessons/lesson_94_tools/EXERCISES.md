# Lesson 94: Exercises

## Easy: code, one call, or an agent?

1. Send a letter three days before a book is due.
2. Turn a long review into one sentence.
3. "Find me something for a rainy weekend. I liked Kim, but I have read it already."
4. Calculate a fee.

## Medium: one more tool

In `my_tool.py`, write a tool `opening_hours`. The model may give a day, but only one of the seven words "monday" to "sunday". Write the class for the inputs, the `Tool`, and `use(inputs: dict) -> str`. On Sunday, the answer is `"closed"`, and on all other days `"10:00 to 18:00"`. A wrong day, or a field that you do not know, must give `"No such tool or inputs."`, and not an exception.

## Hard: an end in time

Four rounds may still take four times 20 seconds. In `my_clock.py`, write a class `Clock(seconds, now=time.monotonic)` with a method `check()`. It raises a `TimeoutError` when the time is over. Then write `run(steps, clock)`: it calls one function after another, and checks the clock **before** each one. It returns the results.

Test it with a pretend clock, without waiting. Why can you not stop a step in the middle this way?

## Quiz

1. Who uses the tool: the model or our app?
2. Why does `my_loans` have no field `member_id`?
3. What is wrong with `getattr(library, call.name)`?
4. Why are 20 rounds more than five times as expensive as 4?
5. What do you improve first if the model takes the wrong tool?
