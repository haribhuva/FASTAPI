# Lesson 99: Exercises

## Easy: where do you look?

1. "Right book found" falls from 95% to 60%.
2. "Right book found" is the same, but "right book named" falls.
3. "Rightly no answer" falls to 10%.
4. In the metrics, `no_source` jumps from 2% to 40%, and you changed nothing.

## Medium: how sure are we?

In `my_luck.py`, write `luck(good: int, count: int) -> tuple[float, float]`. It returns the lowest and the highest share that is still likely: `share ± 1.96 * sqrt(share * (1 - share) / count)`, cut off at 0 and 1. (You do not need to know where the formula comes from. 1.96 is a fixed number from statistics. It means: in about 95 of 100 cases, the true share lies between the two numbers.)

Calculate it for 14 of 16, and for 875 of 1,000. What does this mean for "version B is 6% better"?

## Hard: no step back

Our check stops only below 80%. So 100% could slowly fall to 81%, and nobody would notice. In `my_guard.py`, write `check(before: dict[str, bool], now: dict[str, bool]) -> list[str]`. It returns the questions that were good before and are bad now. New questions do not count. If an old question is missing, raise a `ValueError`, because otherwise one could "repair" a bad question by deleting it.

Write `save(path, results)` and `load(path)` with JSON, so that a run can be compared with the last good one.

## Quiz

1. Why do we need questions that have no answer in our books?
2. Why three numbers, and not one?
3. Why is our 100% with the real embedder too good?
4. Why does the check on GitHub use the pretend model?
5. What do you do with a complaint of a member?
