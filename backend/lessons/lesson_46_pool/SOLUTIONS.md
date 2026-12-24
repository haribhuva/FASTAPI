# Lesson 46: Solutions

## Easy

1. 50 × 0.1 = **5**. That is the average, so the pool should be somewhat larger.
2. No. 6 × (10 + 10) = 120. It works on quiet days, and fails on the busiest one.
3. Somebody holds connections without using them: waiting for a website, or for a file, between two questions.

## Medium

`my_counter.py`:

```python
from threading import Lock

from sqlalchemy import Engine, event

from lessons.lesson_46_pool.library import Visit, all_at_once


def most_in_use(engine: Engine, visit: Visit, visitors: int) -> int:
    lock = Lock()
    now = most = 0

    def lent(*_: object) -> None:
        nonlocal now, most
        with lock:
            now += 1
            most = max(most, now)

    def returned(*_: object) -> None:
        nonlocal now
        with lock:
            now -= 1

    event.listen(engine, "checkout", lent)
    event.listen(engine, "checkin", returned)
    all_at_once(engine, visit, visitors)
    return most
```

`test_my_counter.py`:

```python
from sqlalchemy import Engine, create_engine

from lessons.lesson_46_pool.my_counter import most_in_use
from lessons.lesson_46_pool.step2_breaks import hold_and_wait
from lessons.lesson_46_pool.step3_better import wait_without_connection


def test_holding_needs_a_connection_for_everybody(postgres: Engine) -> None:
    engine = create_engine(postgres.url, pool_size=20)
    assert most_in_use(engine, hold_and_wait, 10) == 10
    engine.dispose()


def test_giving_back_never_needs_more(postgres: Engine) -> None:
    engine = create_engine(postgres.url, pool_size=20)
    assert most_in_use(engine, wait_without_connection, 10) <= 10
    engine.dispose()
```

The second test cannot promise a small number. If all ten ask their quick question in the same moment, ten connections are busy for that moment. Print the number a few times. The difference is the time, and not always the peak.

## Hard

`my_order.py`:

```python
from sqlalchemy import Engine, update
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Book
from lessons.lesson_46_pool.library import ask_other_library


def order(engine: Engine, book_id: int) -> None:
    """Order one more copy from the other library, and put it on the shelf."""
    with Session(engine) as session:
        session.get_one(Book, book_id)  # an unknown book stops here
    ask_other_library()
    with Session(engine) as session:
        one_more = update(Book).where(Book.id == book_id).values(copies=Book.copies + 1)
        if session.execute(one_more).rowcount == 0:
            raise LookupError("The book was deleted in the meantime")
        session.commit()
```

`test_my_order.py`:

```python
import pytest
from sqlalchemy import Engine, create_engine, delete
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Book, fill
from lessons.lesson_46_pool.library import all_at_once
from lessons.lesson_46_pool.my_order import order


def test_thirty_orders_with_three_connections(postgres: Engine) -> None:
    fill(postgres, copies=1)
    small = create_engine(postgres.url, pool_size=3, max_overflow=0, pool_timeout=2)
    answers, _ = all_at_once(small, lambda engine: order(engine, 1), visitors=30)
    small.dispose()
    assert answers == {"ok": 30}
    with Session(postgres) as session:
        assert session.get_one(Book, 1).copies == 31


def test_the_book_may_disappear(
    postgres: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    fill(postgres)

    def delete_it() -> None:
        with Session(postgres) as session:
            session.execute(delete(Book).where(Book.id == 1))
            session.commit()

    monkeypatch.setattr("lessons.lesson_46_pool.my_order.ask_other_library", delete_it)
    with pytest.raises(LookupError):
        order(postgres, 1)
```

The old code read `copies`, waited, and wrote the old number plus one. Orders that read the same number overwrote each other. `copies = copies + 1` inside the database cannot lose one.

This is the price of giving the connection back: between the two sessions, the world may change. So the second part must check again.

## Quiz

1. All connections are held by requests that wait for the website. The other pages find an empty pool.
2. At `commit()`, at `rollback()`, and when it is closed at the end of `with`.
3. The connections are still held too long. And the server allows only 100 for everybody.
4. `pool_timeout` limits the waiting for a free connection. `statement_timeout` limits one command that is already running.
5. 503 says "not now, try again". Nothing is broken, the library is only busy. A 500 says that we made a mistake.
