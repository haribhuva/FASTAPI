# Lesson 46: Exercises

## Easy: calculate

1. 50 visits come each second. Each one keeps a connection for 0.1 seconds. How many connections are busy, on average?
2. The app runs six times, with `pool_size=10` and `max_overflow=10`. The server allows 100 connections. Is that safe?
3. The log says `QueuePool limit reached`, but the processor of the database is almost idle. What do you look for?

## Medium: count the connections in use

In `my_counter.py` in this folder, write `most_in_use(engine, visit, visitors) -> int`. It runs `all_at_once`, and returns the **largest** number of connections that were in use at one moment.

SQLAlchemy tells you when a connection is lent, and when it comes back:

```python
event.listen(engine, "checkout", lent)  # calls lent(connection, record, proxy)
event.listen(engine, "checkin", returned)  # calls returned(connection, record)
```

Several threads count at the same time, so protect the counter with a `threading.Lock`.

In `test_my_counter.py`, check that `hold_and_wait` needs 10 connections for 10 visitors. Then print the number for `wait_without_connection` a few times. Why can you not promise an exact number there? Use an engine with `pool_size=20`:

```python
engine = create_engine(postgres.url, pool_size=20)
```

```bash
uv run pytest lessons/lesson_46_pool/test_my_counter.py
```

## Hard: order a book

This function holds its connection while it waits. In `my_order.py`, repair it:

```python
def order(engine: Engine, book_id: int) -> None:
    """Order one more copy from the other library, and put it on the shelf."""
    with Session(engine) as session:
        book = session.get_one(Book, book_id)
        ask_other_library()
        book.copies += 1
        session.commit()
```

Use `Book` and `fill` from `lessons.lesson_39_last_copy.library`.

1. 30 orders at the same moment must all work, with only three connections.
2. At the end, there must be exactly 30 copies more. (Why does the old code lose some? Remember lesson 39.)
3. While you wait, somebody may delete the book. Then raise a `LookupError`.

Test 1 and 2 with `all_at_once` from `lessons.lesson_46_pool.library`. For 3, order a book that disappears during the wait. `monkeypatch.setattr("lessons.lesson_46_pool.my_order.ask_other_library", delete_it)` replaces the slow library by your own function `delete_it`.

## Quiz

1. Why can a slow website outside stop pages that never use it?
2. When does a `Session` give its connection back?
3. Why does `pool_size=200` not repair an empty pool?
4. What is the difference between `pool_timeout` and `statement_timeout`?
5. Why does the visitor get a 503 here, and not a 500?
