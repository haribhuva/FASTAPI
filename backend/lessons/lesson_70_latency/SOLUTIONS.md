# Lesson 70: Solutions

## Easy

In order: `20 20 20 25 25 30 30 35 40 900`

1. p50 is place 5: **25 ms**.
2. p90 is place 9: **40 ms**.
3. The sum is 1,145, so the average is **114.5 ms**. Only one visitor waited longer. The other nine waited 40 ms or less.

## Medium

`my_goal.py`:

```python
from lessons.lesson_70_latency.step1_works import percentile


def reached(times: list[float], percent: float, limit: float) -> bool:
    if len(times) < 100:
        raise ValueError("too few visits to say anything")
    return percentile(times, percent) <= limit
```

`test_my_goal.py`:

```python
import pytest

from lessons.lesson_70_latency.my_goal import reached


def test_a_good_day() -> None:
    assert reached([20.0] * 95 + [900.0] * 5, percent=95, limit=200)


def test_one_slow_visitor_too_many() -> None:
    assert not reached([20.0] * 94 + [900.0] * 6, percent=95, limit=200)


def test_too_few_visits() -> None:
    with pytest.raises(ValueError, match="too few"):
        reached([20.0] * 99, percent=95, limit=200)
```

The first two tests lie directly on both sides of the border. There, mistakes with "one too many" show themselves.

## Hard

`my_page.py`:

```python
import random


def slow_pages(requests: int, chance: float, visits: int = 100_000) -> float:
    dice = random.Random(1)
    slow = sum(
        any(dice.random() < chance for _ in range(requests)) for _ in range(visits)
    )
    return slow / visits


if __name__ == "__main__":
    print(f"played:     {slow_pages(20, 0.01):.3f}")
    print(f"calculated: {1 - 0.99**20:.3f}")
```

About **18 of 100** visitors meet at least one slow request.

The formula: one request is quick with a chance of 0.99. All twenty are quick with a chance of 0.99 × 0.99 × ..., twenty times. That is 0.818. The rest, 0.182, meets a slow one.

So "only 1 of 100" is felt by almost every fifth visitor. This is why p99 matters. (The formula expects that the slow moments do not come together. In real life, they often do.)

## Quiz

1. Latency is how long one visitor waits. Throughput is how many are served each second.
2. A few visitors wait very much longer than most. Look at p99.
3. You cannot know it from these two numbers. You need the single times. It is only certain that it lies between the two.
4. All the visitors who would have come while the server stood still.
5. The throughput stays the same. The latency about doubles.
