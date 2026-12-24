# Lesson 4: Exercises

Write your answers in new files in the `lesson_04_classes_decorators` folder. Run them from
`backend`, as in lesson 3.

## Easy: a book class

In `my_book.py`, make a dataclass called `Book` with a `title`, an `author`, and a number
of `copies` that starts at 1. Make two books and print them.

Hint: start the file with `from dataclasses import dataclass`. For a number, a normal
starting value is safe: `copies: int = 1`. Put `copies` last, because attributes with a
starting value must come after those without one.

## Medium: lending a copy

Continue in `my_book.py`. Add a method called `lend` to `Book`. It takes one copy away. If there are no copies left,
it must refuse with a `ValueError` and a clear message.

Hint: `self.copies = self.copies - 1` takes one away.

Then lend a book that has one copy, twice. Show the refusal with `try` and `except`.

## Hard: a decorator that counts

In `my_counter.py`, write a decorator called `count_uses`. Each time the decorated function
is used, it adds the function's name to a list called `uses`. Use it on `late_fee`, call
`late_fee` three times, and print how many times it was used.

Start with this:

```python
from collections.abc import Callable
from functools import wraps

uses: list[str] = []


def count_uses(rule: Callable[[int], int]) -> Callable[[int], int]:
    # Your code goes here, with 4 spaces before each line.
```

Below it, write `late_fee` with `@count_uses` above it. Your wrapper looks like the one in
`announce`, but it adds to the list instead of printing. `len(uses)` tells you how many
items are in the list.

Then answer: this list **is** shared by everything. Why is that right here, when it was
wrong for members?

## Quiz

1. What is the difference between a class and an object?
2. What is `self`?
3. Write `@announce` above `def late_fee` in the longer way.
4. A decorated function suddenly gives back `None`. What do you check first?
5. Why did Ravi see Asha's book?
