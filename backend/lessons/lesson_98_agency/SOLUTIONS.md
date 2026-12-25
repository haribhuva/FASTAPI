# Lesson 98: Solutions

## Easy

1. Yes. It only reads, and only their own data.
2. No. It cannot be undone.
3. No. It goes to somebody else, and it is a way out for data.
4. Yes. It is small, and can be undone. The answer should say that it was done.

## Medium

`my_links.py`:

```python
import re


def split(answer: str, known: set[int]) -> list[str | int]:
    parts: list[str | int] = []
    end = 0
    for mark in re.finditer(r"\{book:(\d{1,9})\}", answer):
        number = int(mark[1])
        if number not in known:
            continue
        if mark.start() > end:
            parts.append(answer[end : mark.start()])
        parts.append(number)
        end = mark.end()
    if end < len(answer):
        parts.append(answer[end:])
    return parts
```

The model cannot choose an address at all. A check of an address has many traps: `https://library.example.evil.com` begins almost like ours. And even our own address can do something, such as `/logout`.

## Hard

`my_button.py`:

```python
import hashlib
import hmac

GOOD_FOR = 5 * 60


def sign(secret: bytes, facts: str) -> str:
    return hmac.new(secret, facts.encode(), hashlib.sha256).hexdigest()


def offer(secret: bytes, member_id: int, book_id: int, now: float) -> str:
    facts = f"{member_id}.{book_id}.{int(now) + GOOD_FOR}"
    return f"{facts}.{sign(secret, facts)}"


def accept(secret: bytes, member_id: int, offer: str, now: float) -> int:
    facts, _, signature = offer.rpartition(".")
    if not hmac.compare_digest(sign(secret, facts), signature):
        raise ValueError("changed")
    member, book, end = map(int, facts.split("."))
    if member != member_id:
        raise ValueError("somebody else's")
    if now >= end:
        raise ValueError("too old")
    return book
```

`test_my_output.py`:

```python
import pytest

from lessons.lesson_98_agency.my_button import accept, offer
from lessons.lesson_98_agency.my_links import split


def test_only_known_books_become_links() -> None:
    text = "Try {book:3} or {book:99}. {book:1}"
    assert split(text, {1, 3}) == ["Try ", 3, " or {book:99}. ", 1]
    assert split("plain", {1}) == ["plain"]
    assert split("[x](https://evil.example)", {1}) == ["[x](https://evil.example)"]


def test_the_button() -> None:
    good = offer(b"secret", 1, 3, now=1_000)
    assert accept(b"secret", 1, good, now=1_100) == 3
    changed = good.replace("1.3.", "1.4.", 1)
    for who, what, when in ((1, changed, 1_100), (2, good, 1_100), (1, good, 1_300)):
        with pytest.raises(ValueError):
            accept(b"secret", who, what, now=when)
```

It is worth it if the action has many details that the person has seen and agreed to, such as "send 200 euros to Ben". For one loan, the normal route checks everything, and the member can bring the book back.

## Quiz

1. An attacker may have chosen it, through a text that the model read.
2. The browser loads it at once, and the address can carry private data.
3. The model can do more than it needs: too many tools, too many rights, or no person in between.
4. The member decides. A trick in a text can then only show a button.
5. No code runs any more. But the address of the attacker is still visible, and people click.
