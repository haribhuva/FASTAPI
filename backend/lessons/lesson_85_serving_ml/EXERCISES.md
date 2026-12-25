# Lesson 85: Exercises

## Easy: once, or each time?

What belongs in the lifespan, and what in each request?

1. Read a file with 400 MB of numbers.
2. Check that the text of the visitor is not too long.
3. Calculate the answer for this text.
4. Check that the model gives a sensible answer to a known question.

## Medium: a model that fails its exam

Before the app starts, the model should answer a few known questions. In `my_exam.py`, write `check(model: ReviewModel) -> None`. It raises a `RuntimeError` if "a wonderful book" is not good, or "a boring book" is not bad.

Test it with the real model, and with one whose weights have the wrong sign. (`ReviewModel(model.meanings, -model.weights)` makes such a model.)

## Hard: change the model without a restart

In `my_shelf.py`, write a class `Shelf` with two methods:

- `current() -> ReviewModel` gives back the model in use.
- `replace(file: Path) -> None` loads a new one, lets it take the exam, and only then puts it in place of the old one.

While a new model is loading, visitors must still get answers from the old one. If the new one fails, the old one stays. Do you need a lock?

## Quiz

1. Why was `/hello` slow in step 2, although it does not use the model?
2. Why does the app not start if the file is missing? Would an error for each visitor not be nicer?
3. What is dangerous about `pickle`?
4. What does numpy do so that threads help here?
5. You start 4 workers. How often is the model in memory?
