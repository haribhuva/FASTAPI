# Lesson 100: Solutions

## Easy

1. `/health/live` does nearly nothing. It says nothing about a search or a loan.
2. An average hides the bad visits (lesson 70). Ask for the p95 and the p99, and for the errors.
3. The testers are polite. When the app is slow, they send less. So the bad time is hardly counted.
4. Near the limit, results jump. Repeat it, and promise a number that works every time.

## Medium

`my_people.py`:

```python
import math


def people(visits_each_second: float, seconds_between_clicks: float) -> int:
    return round(visits_each_second * seconds_between_clicks)


def processes(
    people: int,
    seconds_between_clicks: float,
    one_process: float,
    reserve: float = 0.5,
) -> int:
    visits = people / seconds_between_clicks
    return max(1, math.ceil(visits / (one_process * (1 - reserve))))
```

`test_my_people.py`:

```python
from lessons.lesson_100_load_test.my_people import people, processes


def test_people() -> None:
    assert people(60, 10) == 600


def test_processes() -> None:
    assert processes(1_000, 10, 60) == 4
    assert processes(1_000, 10, 60, reserve=0) == 2
    assert processes(1, 10, 60) == 1
```

1,000 people make 100 visits each second. If half of each process stays free, you need 4. The reserve is for the moment when they all come at once, and for the time when one process is being replaced.

This calculation is only right as long as the database keeps up (lesson 82). So test it.

## Hard

`my_edge.py`:

```python
from collections.abc import Callable

TIMES = 3


def find_edge(
    good: Callable[[float], bool], low: float, high: float, width: float
) -> float:
    def surely_good(speed: float) -> bool:
        return all(good(speed) for _ in range(TIMES))

    if not surely_good(low):
        return 0
    if surely_good(high):
        return high
    while high - low > width:
        middle = (low + high) / 2
        if surely_good(middle):
            low = middle
        else:
            high = middle
    return low
```

`test_my_edge.py`:

```python
from itertools import count

import pytest
from lessons.lesson_100_load_test.my_edge import find_edge


@pytest.mark.parametrize("edge", [11, 63.5, 99])
def test_the_edge_is_found(edge: float) -> None:
    found = find_edge(lambda speed: speed <= edge, 10, 100, 1)
    assert edge - 1 <= found <= edge


def test_all_or_nothing() -> None:
    assert find_edge(lambda speed: False, 10, 100, 1) == 0
    assert find_edge(lambda speed: True, 10, 100, 1) == 100


def test_good_only_sometimes_is_not_good() -> None:
    number = count()
    found = find_edge(lambda speed: speed <= 50 or next(number) % 3 != 2, 10, 100, 1)
    assert found <= 51
```

From 10 to 100, 7 steps are enough to know the edge to within 1. But each step means up to three tests. With 5 seconds for each, that is still nearly two minutes. So choose `width` not smaller than you need.

## Quiz

1. Otherwise we take whatever comes out, and call it good.
2. Those with a connection waited for a thread, and those with a thread waited for a connection. All were waiting, and nobody was working.
3. Then at least 10 threads are always free, so whoever has a connection can finish.
4. The visitor knows what is going on, and can try again. And the app keeps its strength for those who are inside.
5. If the tool is too slow, its waiting time looks like that of the app.
