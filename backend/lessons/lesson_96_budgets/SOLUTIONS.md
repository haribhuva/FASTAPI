# Lesson 96: Solutions

## Easy

1. Yes.
2. No.
3. Yes.
4. No. It tells something about the reader.

## Medium

`my_alarm.py`:

```python
from datetime import date
from threading import Lock


class Alarm:
    def __init__(self, most: int) -> None:
        self.border = most * 8 // 10
        self.told: date | None = None
        self.lock = Lock()

    def note(self, day: date, spent: int) -> bool:
        with self.lock:
            if spent < self.border or self.told == day:
                return False
            self.told = day
            return True
```

With three copies of the app, there would be three warnings. A better place is the alarm of your metrics (lesson 77).

## Hard

`my_crowd.py`:

```python
from collections.abc import Callable
from concurrent.futures import Future
from threading import Lock

waiting: dict[str, Future[str]] = {}
lock = Lock()


def ask_once(key: str, ask: Callable[[], str]) -> str:
    with lock:
        ticket = waiting.get(key)
        first = ticket is None
        if first:
            ticket = waiting[key] = Future()
    if not first:
        return ticket.result(timeout=60)
    try:
        answer = ask()
        ticket.set_result(answer)
        return answer
    except Exception as error:
        ticket.set_exception(error)
        raise
    finally:
        with lock:
            del waiting[key]
```

`test_my_budget.py`:

```python
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from threading import Barrier

import pytest

from lessons.lesson_96_budgets.my_alarm import Alarm
from lessons.lesson_96_budgets.my_crowd import ask_once


def test_one_warning_a_day() -> None:
    alarm, monday, tuesday = Alarm(100), date(2026, 3, 2), date(2026, 3, 3)
    assert [alarm.note(monday, spent) for spent in (10, 80, 90)] == [False, True, False]
    assert not alarm.note(tuesday, 5)
    assert alarm.note(tuesday, 81)


def test_a_crowd_asks_once() -> None:
    asked, door = [], Barrier(30)

    def ask() -> str:
        asked.append(1)
        time.sleep(0.5)
        return "Moby-Dick"

    def pupil(_: int) -> str:
        door.wait()
        return ask_once("whale", ask)

    with ThreadPoolExecutor(30) as pool:
        assert set(pool.map(pupil, range(30))) == {"Moby-Dick"}
    assert len(asked) == 1


def test_an_error_is_not_kept() -> None:
    def fail() -> str:
        raise ConnectionError

    with pytest.raises(ConnectionError):
        ask_once("x", fail)
    assert ask_once("x", lambda: "fine") == "fine"
```

Each copy of the app has its own `waiting`. So with three copies, there are at most three questions. That is usually good enough. For exactly one, you need a lock in Redis.

## Quiz

1. While the model is writing, the bill is still empty. All who come in this time get through.
2. Somebody can make many accounts. And many honest members together also cost a lot.
3. The highest price, because we do not know the real one.
4. It would be tried again, and each try costs money.
5. Another model gives other answers. Without it, you would see old ones after a change.
