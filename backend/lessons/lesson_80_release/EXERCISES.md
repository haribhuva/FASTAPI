# Lesson 80: Exercises

## Easy: may both versions live with it?

You release with old and new copies side by side. Which changes are safe in **one** release?

1. A new table that only the new version uses.
2. Delete a column that the old version still reads.
3. A new column that may be empty.
4. A new column that must not be empty, and has no default.
5. Rename a column.

## Medium: which check first?

In `my_order.py`, write a function `best_order(checks: dict[str, tuple[float, float]]) -> list[str]`. For each check, you know how many seconds it needs, and how often it fails (0.2 means: 2 of 10 times).

A good first check is quick and fails often. So sort by `seconds / chance`, the smallest first. A check that never fails goes to the end.

Test it with: style (2 s, 0.2), all tests (120 s, 0.3), build the image (60 s, 0.02), a check that never fails (1 s, 0).

## Hard: only a few visitors at first

In `my_canary.py`, write a function `release_carefully(door, version, port) -> bool`. (Take `Copy` and `Door` from `library.py`.)

1. Start the new copy, and wait until it is ready.
2. Put it **beside** the old copies into the door, so that both get visitors.
3. Ask the new copy 20 times directly. If one answer begins with `error`, take it out again, stop it, and return `False`.
4. Otherwise take out and stop the old copies.

Test the good case with a crowd: both versions must have answered for a while, and nobody saw an error.

## Quiz

1. What do CI and CD stand for, and what is the difference?
2. Why must the old version be able to live with the new tables?
3. What happens in our release if the new version is not ready?
4. Why does side by side need more connections to the database?
5. Why are small releases safer than large ones?
