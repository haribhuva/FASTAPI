# Lesson 86: Exercises

## Easy: does it help?

Would you collect questions in a box?

1. 2,000 questions each second, and each needs the same large table.
2. One question each minute.
3. 5,000 books must get embeddings tonight.
4. You ask an LLM at a provider.

## Medium: how full are the boxes?

In `my_counting.py`, write a class `CountingBatcher(Batcher)`. It remembers the size of each box in a list `sizes`. Let 10 visitors come at once, and then one alone. What stands in the list?

## Hard: a box that knows the time

Some visitors give up after a while. In `my_patient.py`, write `ask(batcher: Batcher, row: np.ndarray, patience: float) -> float | None`. It gives back `None` if there is no answer after `patience` seconds.

Then show that the model does not calculate for somebody who has already left. (Look at `answer.done()` in `work`.)

## Quiz

1. Why is calculating 32 texts together quicker than one by one?
2. What is wrong with "wait until the box is full"?
3. When does the clock for a box start?
4. Why did one single visitor get slower answers?
5. Why does the queue need an end?
