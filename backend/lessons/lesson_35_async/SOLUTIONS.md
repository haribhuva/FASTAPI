# Lesson 35: Solutions

## Easy

Lines 2, 4, 5 and 6 ask the database, so they need `await`. Lines 1 and 3 only change things in memory.

## Medium

`my_average.py`:

```python
from sqlalchemy.orm import selectinload

from lessons.lesson_35_async.library import Book, NewSession


def average(book: Book) -> float:
    stars = [review.stars for review in book.reviews]
    return sum(stars) / len(stars)


async def average_in_advance(new_session: NewSession, book_id: int) -> float:
    async with new_session() as session:
        in_advance = [selectinload(Book.reviews)]
        book = await session.get_one(Book, book_id, options=in_advance)
        return average(book)


async def average_by_name(new_session: NewSession, book_id: int) -> float:
    async with new_session() as session:
        book = await session.get_one(Book, book_id)
        await session.refresh(book, ["reviews"])
        return average(book)
```

`test_my_average.py`:

```python
from pathlib import Path

import pytest

from lessons.lesson_35_async.library import open_library
from lessons.lesson_35_async.my_average import average_by_name, average_in_advance

pytestmark = pytest.mark.anyio


async def test_both_ways_give_the_average(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    assert await average_in_advance(new_session, 1) == 4.0
    assert await average_by_name(new_session, 1) == 4.0
    await engine.dispose()
```

`average` is a normal function. It may be one, because all reviews are on the desk already.

## Hard

`my_many.py`:

```python
import asyncio

from lessons.lesson_35_async.library import Book, NewSession


async def title(new_session: NewSession, book_id: int) -> str:
    async with new_session() as session:
        book = await session.get_one(Book, book_id)
        return book.title


async def titles(new_session: NewSession, book_ids: list[int]) -> list[str]:
    return await asyncio.gather(*[title(new_session, n) for n in book_ids])
```

`test_my_many.py`:

```python
from pathlib import Path

import pytest

from lessons.lesson_35_async.library import open_library
from lessons.lesson_35_async.my_many import titles

pytestmark = pytest.mark.anyio


async def test_the_titles_come_in_the_right_order(tmp_path: Path) -> None:
    engine, new_session = await open_library(tmp_path)
    expected = [f"Book {n}" for n in range(1, 11)]
    assert await titles(new_session, list(range(1, 11))) == expected
    await engine.dispose()
```

`gather` keeps the order of the tasks, whichever ends first.

It is not a good way to read ten books. It sends ten questions and uses up to ten connections. One question is enough: `select(Book.title).where(Book.id.in_(book_ids)).order_by(Book.id)`. This sorts by id, not by the order of your list. Many tasks at the same time are useful for **different** things that all take long, such as three slow web services.

## Quiz

1. Something asked the database at a place without `await`. Most often, it was a relationship that nobody had loaded.
2. Otherwise all objects are old after a commit. Then the next `book.title` asks the database, without `await`.
3. A session is one desk with one transaction. If several tasks use it at once, they disturb each other's work.
4. No. In our measurement, it was about three times slower. It lets one thread serve others while it waits.
5. When there is little waiting, as with SQLite, and when you want simpler code.
