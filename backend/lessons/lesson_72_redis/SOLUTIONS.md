# Lesson 72: Solutions

## Easy

1. No. An old number leads to "I saw a free copy!", and to a refusal. And the question is quick.
2. Yes, for hours. They change rarely, are the same for everybody, and are asked often.
3. No. It is private. After a logout, or if somebody loses their rights, an old answer is a security hole.
4. Yes. Last year does not change any more, and counting is slow.
5. No. It needs about 2 ms already, and it would have to be deleted after each loan.

## Medium

`my_count.py`:

```python
from pydantic import TypeAdapter
from sqlalchemy import Engine, text

from app.cache import Cache

NUMBER = TypeAdapter(int)


def count_reviews(cache: Cache, engine: Engine, book_id: int) -> int:
    def ask() -> int:
        question = text("SELECT count(*) FROM reviews WHERE book_id = :book")
        with engine.connect() as connection:
            return connection.scalar(question, {"book": book_id})

    return cache.get_or_make(f"count:{book_id}", 30, NUMBER, ask)
```

`test_my_count.py`:

```python
from sqlalchemy import Engine

from app.cache import Cache
from lessons.lesson_72_redis.library import add_bad_reviews
from lessons.lesson_72_redis.my_count import count_reviews
from lessons.lesson_72_redis.test_lesson import cache, engine  # noqa: F401


def test_each_book_has_its_own_answer(cache: Cache, engine: Engine) -> None:  # noqa: F811
    add_bad_reviews(engine, book_id=1, number=10)
    assert count_reviews(cache, engine, 1) == 15
    assert count_reviews(cache, engine, 2) == 5
```

Without the number in the key, book 2 gets the answer of book 1, and the test says `assert 15 == 5`.

## Hard

`test_my_gap.py`:

```python
from sqlalchemy import Engine

from app.cache import Cache
from lessons.lesson_72_redis.library import ask_database
from lessons.lesson_72_redis.step3_better import KIND, best_books, review_badly
from lessons.lesson_72_redis.test_lesson import cache, engine  # noqa: F401


def test_an_old_answer_slips_in(cache: Cache, engine: Engine) -> None:  # noqa: F811
    def ask_slowly() -> list[list[float]]:
        old = ask_database(engine)
        # While our answer is on its way, somebody else changes everything.
        review_badly(cache, engine, int(old[0][0]))
        return old

    old = cache.get_or_make("best", 60, KIND, ask_slowly)
    assert best_books(cache, engine) == old
    assert ask_database(engine) != old
    assert cache.client.ttl(cache.prefix + "best") <= 60
```

The mistake lasts at most 60 seconds, until the end of the key.

A second deletion, a little later, makes the gap smaller. It does not close it, because nobody knows how slow the first visitor is. If an answer must never be old, do not cache it.

## Quiz

1. A hit: the answer is in the cache. A miss: it is not, and we ask the database.
2. Somebody forgets a place that changes the data. Or Redis was not reachable just when we wanted to delete. Or the small gap. The end repairs all of them.
3. Before the commit, everybody else still reads the old data, and would save them again.
4. The number of the member was missing.
5. That some pages are slower. Nothing else.
