# Lesson 71: Solutions

## Easy

1. `execute`, the questions to the database: 1.9 of about 2 seconds.
2. It only gives orders. The time is spent in the functions that it calls.
3. The 400 in `ncalls`. One report asks 400 questions. This is N+1 from lesson 33. The repair is one question instead of 400, and not a faster `execute`.
4. 0.04 seconds, of 2. Nobody notices.

## Medium

Twice as many titles take about **four** times as long. `titles.count` looks at the whole list, and it is called once for each title. So it is n × n looks.

`my_search.py`:

```python
from collections import Counter


def find_doubles(titles: list[str]) -> list[str]:
    """Titles that appear more than once, each one named once."""
    doubles = []
    for title in titles:
        if titles.count(title) > 1 and title not in doubles:
            doubles.append(title)
    return doubles


def find_doubles_fast(titles: list[str]) -> list[str]:
    # A Counter is a dictionary. It keeps the order of the first appearance.
    return [title for title, count in Counter(titles).items() if count > 1]
```

`test_my_search.py`:

```python
import random

from lessons.lesson_71_profiling.my_search import find_doubles, find_doubles_fast


def test_a_small_example() -> None:
    assert find_doubles_fast(["Dune", "Emma", "Kim", "Emma", "Dune"]) == [
        "Dune",
        "Emma",
    ]


def test_both_always_agree() -> None:
    dice = random.Random(3)
    for _ in range(50):
        titles = [str(dice.randrange(30)) for _ in range(60)]
        assert find_doubles_fast(titles) == find_doubles(titles)
```

The second test lets the old, slow version check the new one. This is a good way to make code faster without changing what it does.

## Hard

`my_steps.py`:

```python
from collections.abc import Callable

from lessons.lesson_71_profiling.library import load_test


def most_visitors(visit: Callable[[], object], limit_ms: float) -> int:
    best = 0
    for visitors in (1, 2, 4, 8, 16, 32, 64):
        result = load_test(visit, visitors=visitors, seconds=0.5)
        print(f"{visitors:3} visitors: {result}")
        if result.p99 > limit_ms:
            break
        best = visitors
    return best


if __name__ == "__main__":
    import threading
    import time

    places = threading.Semaphore(4)

    def visit() -> None:
        with places:
            time.sleep(0.010)

    print("within 15 ms:", most_visitors(visit, limit_ms=15))
```

The answer is 4. With 8 visitors, four of them always stand in line. A `Semaphore` does not care who came first, so a few had bad luck again and again: our p99 was half a second, although p50 stayed at 10 ms.

This tester is a **polite** one, as in lesson 70: each visitor waits for the answer before they ask again. So it says how many visitors can be inside at once. It does not say what happens if 100 new ones come each second, whether you are ready or not.

## Quiz

1. The profiler tells which function needs the time. The load test tells how many visitors are served, and how long they wait.
2. 5%.
3. One run may be slow by chance. The average of twenty is steadier.
4. In the things that Python waits for: the database, other services, locks.
5. For them, it is an attack. It may also be forbidden by law.
