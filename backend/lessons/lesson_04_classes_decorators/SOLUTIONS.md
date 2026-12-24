# Lesson 4: Solutions

## Easy and medium

```python
from dataclasses import dataclass


@dataclass
class Book:
    title: str
    author: str
    copies: int = 1

    def lend(self) -> None:
        if self.copies == 0:
            raise ValueError(f"No copies of {self.title} are left")
        self.copies = self.copies - 1


emma = Book("Emma", "Jane Austen")
dune = Book("Dune", "Frank Herbert", copies=3)
print(emma)
print(dune)

emma.lend()
try:
    emma.lend()
except ValueError as problem:
    print("Refused:", problem)
```

The check comes **before** the change. If we took the copy away first and checked later, a
refusal could leave the book with -1 copies.

A plain number is safe as a starting value, because a number cannot be changed in place.
`self.copies = ...` puts a new number on this one book only.

## Hard

```python
from collections.abc import Callable
from functools import wraps

uses: list[str] = []


def count_uses(rule: Callable[[int], int]) -> Callable[[int], int]:
    @wraps(rule)
    def wrapper(value: int) -> int:
        uses.append(rule.__name__)
        return rule(value)

    return wrapper


@count_uses
def late_fee(days_late: int) -> int:
    return 5 * days_late


late_fee(1)
late_fee(2)
late_fee(3)
print("Used", len(uses), "times")
```

It prints `Used 3 times`.

Sharing is right here because we want **one** total for the whole program. It was wrong for
members because each member's books are private to them. The question is always: "Whose data
is this?"

This simple list keeps growing for as long as the program runs. That is fine for an
exercise. A real app would keep a number instead.

## Quiz

1. A class describes what every member has. An object is one actual member.
2. The particular object that the method was called on.
3. `late_fee = announce(late_fee)`, placed after the function.
4. Check that the wrapper has `return` in front of the call to the real function.
5. The list was on the class, so there was only one, and every member used it.
