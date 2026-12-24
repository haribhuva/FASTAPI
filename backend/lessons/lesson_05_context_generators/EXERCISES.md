# Lesson 5: Exercises

Write your answers in new files in the `lesson_05_context_generators` folder. Run them from
`backend`, as before.

## Easy: count down

In `my_countdown.py`, write a generator called `countdown(start)`. For `countdown(3)`, a
`for` loop should print 3, 2 and 1.

Hint: `while number > 0:` repeats the lines inside it for as long as the condition is true.
Take 1 away each time. If the program never stops, press Ctrl+C. For the type hint, start the
file with `from collections.abc import Iterator`.

## Medium: only the long books

In `my_filter.py`, write a generator called `long_books(page_counts, minimum)`. It takes a
list of numbers, and hands over only those that are at least `minimum`. Try it with
`[310, 90, 288, 45]` and a minimum of 100.

Hint: `>=` means "is this or more".

Then store the generator in a variable, and go through it with **two** `for` loops. The second
loop starts at the left edge, below the first. What does the second loop print, and why?

## Hard: borrow and return

In `my_loan.py`, start with this:

```python
from collections.abc import Iterator
from contextlib import contextmanager

shelf = ["Dune", "Emma"]
```

1. Write a context manager called `borrowed(title)`. It takes the book off the shelf at the
   start and puts it back at the end. Copy the shape of `use_room`: `@contextmanager` above the
   function, then `try`, `yield` and `finally`.
2. Use it, and print the shelf inside the `with`, and again after it.
3. Use it again, but raise a `ValueError` inside the `with`. Handle the error with `try` and
   `except`. Show that the book is back.

Hint: `shelf.remove(title)` takes a book off, and `shelf.append(title)` puts it back.

## Quiz

1. What does `with` promise?
2. When does `finally` run?
3. What is the difference between `return` and `yield`?
4. In `step2_breaks.py`, why did Meera fail?
5. When is a list better than a generator?
