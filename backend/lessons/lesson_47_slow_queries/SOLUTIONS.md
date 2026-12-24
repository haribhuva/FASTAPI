# Lesson 47: Solutions

## Easy

1. The slow log. Then `EXPLAIN ANALYZE`.
2. Counting the calls. This is N+1.
3. A replica can help here, or a cache.

And no: the replica may be late. The main database decides, with its `UNIQUE` rule.

## Medium

`my_counter.py`:

```python
from collections import Counter
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import Engine, event


@contextmanager
def count_questions(engine: Engine) -> Iterator[Counter]:
    counted: Counter = Counter()

    def one_more(connection, cursor, command, *rest) -> None:  # noqa: ANN001
        counted[command] += 1

    event.listen(engine, "before_cursor_execute", one_more)
    try:
        yield counted
    finally:
        event.remove(engine, "before_cursor_execute", one_more)
```

`test_my_counter.py`:

```python
from sqlalchemy import Engine

from lessons.lesson_47_slow_queries.library import a_normal_day, fill
from lessons.lesson_47_slow_queries.my_counter import count_questions


def test_every_question_is_counted(postgres: Engine) -> None:
    fill(postgres, books=5_000)
    with count_questions(postgres) as counted:
        a_normal_day(postgres)
    (command, times), _ = counted.most_common(2)
    assert "WHERE id" in command
    assert times == 3_000
    a_normal_day(postgres)
    assert counted[command] == 3_000
```

## Hard

`my_report.py`:

```python
import logging
import time
from threading import Lock

from sqlalchemy import Engine, event

logger = logging.getLogger("library.slow")


def report_slow_once(engine: Engine, limit: float, pause: float) -> None:
    lock = Lock()
    last_warning: dict[str, float] = {}
    times: dict[str, int] = {}

    def begin(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        context.started = time.perf_counter()

    def end(connection, cursor, command, values, context, many) -> None:  # noqa: ANN001
        now = time.perf_counter()
        needed = now - context.started
        if needed <= limit:
            return
        with lock:
            times[command] = times.get(command, 0) + 1
            if command in last_warning and now - last_warning[command] < pause:
                return
            last_warning[command] = now
            how_often = times.pop(command)
        logger.warning("%.0f ms (%s times): %s", needed * 1000, how_often, command)

    event.listen(engine, "before_cursor_execute", begin)
    event.listen(engine, "after_cursor_execute", end)
```

`test_my_report.py`:

```python
import time

import pytest
from sqlalchemy import Engine, text

from lessons.lesson_47_slow_queries.my_report import report_slow_once


def test_the_same_warning_comes_only_now_and_then(
    postgres: Engine, caplog: pytest.LogCaptureFixture
) -> None:
    report_slow_once(postgres, limit=0.01, pause=0.5)
    with postgres.connect() as connection:
        for _ in range(5):
            connection.execute(text("SELECT pg_sleep(0.02)"))
        assert len(caplog.records) == 1
        time.sleep(0.6)
        connection.execute(text("SELECT pg_sleep(0.02)"))
    assert len(caplog.records) == 2
    assert "(5 times)" in caplog.text
```

The first warning counts itself. After it come four silent ones, and the last one makes five. The slow writing into the log happens outside the lock, so the other threads need not wait for it.

One weakness: the dictionary keeps every different command for ever. That is fine, as long as values are never written into the SQL text.

## Quiz

1. A small one that is asked very often.
2. Values may be private: names, email addresses, passwords.
3. In the 3,000 trips between app and server, and in the work of Python around them.
4. After you have changed something, you must see your own change. So for a while, you read from the main database.
5. It repeats every change, also a wrong `DELETE`.
