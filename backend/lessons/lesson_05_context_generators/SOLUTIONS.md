# Lesson 5: Solutions

## Easy

```python
from collections.abc import Iterator


def countdown(start: int) -> Iterator[int]:
    number = start
    while number > 0:
        yield number
        number = number - 1


for number in countdown(3):
    print(number)
```

After each `yield`, the function waits. It takes 1 away only when the loop asks for the next
number.

## Medium

```python
from collections.abc import Iterator


def long_books(page_counts: list[int], minimum: int) -> Iterator[int]:
    for pages in page_counts:
        if pages >= minimum:
            yield pages


found = long_books([310, 90, 288, 45], 100)
for pages in found:
    print("First loop:", pages)
for pages in found:
    print("Second loop:", pages)
```

```text
First loop: 310
First loop: 288
```

The second loop prints nothing, and there is no error. The generator was already finished. If
you need the values twice, make a list first: `found = list(long_books(...))`.

## Hard

```python
from collections.abc import Iterator
from contextlib import contextmanager

shelf = ["Dune", "Emma"]


@contextmanager
def borrowed(title: str) -> Iterator[None]:
    shelf.remove(title)
    try:
        yield
    finally:
        shelf.append(title)


with borrowed("Dune"):
    print("During the loan:", shelf)
print("After the loan:", shelf)

try:
    with borrowed("Emma"):
        raise ValueError("The visitor dropped the book")
except ValueError as problem:
    print("Problem:", problem)
print("After the problem:", shelf)
```

```text
During the loan: ['Emma']
After the loan: ['Emma', 'Dune']
Problem: The visitor dropped the book
After the problem: ['Dune', 'Emma']
```

`shelf.remove(title)` is **before** `try`. If the book is not on the shelf, `remove` fails, and
we must not "put back" a book that we never took.

The order of the books changed, because `append` adds to the end.

## Quiz

1. The clean-up step happens at the end, even if the lines inside fail.
2. At the end, after success and after failure. It cannot run if the program is killed.
3. `return` gives one answer and ends. `yield` hands over a value and pauses, ready to
   continue.
4. Ravi's error skipped the line that unlocks the room, so it stayed locked.
5. When you need the values more than once, or need their number, or need to sort them.
