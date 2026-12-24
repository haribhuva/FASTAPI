# Lesson 3: Solutions

## Easy

```python
def book_label(title: str, author: str) -> str:
    return f"{title} by {author}"


if __name__ == "__main__":
    print(book_label("Emma", "Jane Austen"))
    print(book_label("Dune", "Frank Herbert"))
```

The function **returns** the text, and the caller decides to print it. That makes it more
useful than a function that prints, because other code can use the answer too.

## Medium

```python
FEE_PER_DAY = 5
HIGHEST_FEE = 100


def capped_fee(days_late: int) -> int:
    if not isinstance(days_late, int):
        raise TypeError(f"days_late must be a whole number, not {days_late!r}")
    if days_late < 0:
        raise ValueError(f"days_late cannot be negative, but it was {days_late}")
    fee = FEE_PER_DAY * days_late
    if fee > HIGHEST_FEE:
        return HIGHEST_FEE
    return fee


if __name__ == "__main__":
    print(capped_fee(0))
    print(capped_fee(3))
    print(capped_fee(20))
    print(capped_fee(21))
```

The answers are 0, 15, 100 and 100. Day 20 reaches the limit exactly, and day 21 would pass
it. Mistakes love to hide at an edge like this.

## Hard

```python
import pytest

from lessons.lesson_03_functions.my_rules import capped_fee


def test_normal_value() -> None:
    assert capped_fee(3) == 15


def test_just_below_the_limit() -> None:
    assert capped_fee(19) == 95


def test_exactly_at_the_limit() -> None:
    assert capped_fee(20) == 100


def test_just_above_the_limit() -> None:
    assert capped_fee(21) == 100


def test_zero() -> None:
    assert capped_fee(0) == 0


def test_text_is_refused() -> None:
    with pytest.raises(TypeError):
        capped_fee("3")


def test_negative_days_are_refused() -> None:
    with pytest.raises(ValueError):
        capped_fee(-1)
```

With the limit changed to 1000, `test_just_above_the_limit` fails, because the fee becomes
105. A test that never fails, even when the code is wrong, gives you false confidence.
Damaging the code on purpose is a good way to test your tests.

## Quiz

1. `3` is a number, so you can do sums with it. `"3"` is text.
2. No. Type hints are notes for people and tools. Check the value yourself.
3. `TypeError` for the wrong kind of value, such as text instead of a number. `ValueError`
   for the right kind with a value that makes no sense, such as -10 days.
4. It catches every problem, including mistakes you did not expect, and hides them.
5. No. Arranging the dictionary costs more than one short search.
