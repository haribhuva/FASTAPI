# Lesson 77: Solutions

## Easy

1. Yes. There are few values.
2. No. Each new member would make a new counter for ever, and it is personal.
3. Yes. All routes stand in your code.
4. No. Visitors can type anything, and it is private.
5. Yes. There are exactly two.

## Medium

`my_goal.py`:

```python
from prometheus_client import CollectorRegistry


def share_within(registry: CollectorRegistry, border: float) -> float:
    labels = {"route": "/books/{book_id}"}
    number = registry.get_sample_value("visit_seconds_count", labels)
    inside = registry.get_sample_value(
        "visit_seconds_bucket", {**labels, "le": str(float(border))}
    )
    if inside is None:
        raise ValueError(f"there is no class that ends at {border}")
    return inside / number
```

`test_my_goal.py`:

```python
import pytest

from lessons.lesson_77_metrics.library import an_hour
from lessons.lesson_77_metrics.my_goal import share_within
from lessons.lesson_77_metrics.step3_better import count_in_classes


def test_the_goal() -> None:
    registry = count_in_classes(an_hour())
    assert share_within(registry, 0.05) == 0.9802
    with pytest.raises(ValueError, match="no class"):
        share_within(registry, 0.07)
```

Between 0.05 and 0.1, we know only how many there are, and not where. So put a border exactly at your goal.

## Hard

`my_sum.py`:

```python
from prometheus_client import CollectorRegistry

from lessons.lesson_77_metrics.library import an_hour
from lessons.lesson_77_metrics.step3_better import (
    BORDERS,
    count_in_classes,
    percentile_from,
)


def add_up(registries: list[CollectorRegistry]) -> dict[float, float]:
    labels = {"route": "/books/{book_id}"}
    return {
        border: sum(
            registry.get_sample_value(
                "visit_seconds_bucket", {**labels, "le": str(float(border))}
            )
            for registry in registries
        )
        for border in BORDERS
    }


def percentile_of(classes: dict[float, float], percent: float) -> float:
    number = classes[BORDERS[-1]]  # all visits end below the last border here
    return next(b for b, count in classes.items() if count >= number * percent / 100)


if __name__ == "__main__":
    hour = an_hour()
    copies = [
        count_in_classes([visit for visit in hour if visit[1] < 1]),
        count_in_classes([visit for visit in hour if visit[1] >= 1]),
    ]
    single = [percentile_from(copy, 98) for copy in copies]
    print("p98 of each copy:   ", single)
    print("their average:      ", sum(single) / 2)
    print("p98 of all together:", percentile_of(add_up(copies), 98))
    print("p99 of all together:", percentile_of(add_up(copies), 99))
```

p99 of all together is 2.5 seconds, because 198 of 10,000 visits are slow. p98 is 0.05 seconds. The average of the two single values is 1.275 seconds, and no visitor is even close to it.

## Quiz

1. Metric: how are all doing? Trace: in which step is the time lost? Log: what exactly happened?
2. It has a fixed number of counters. Each visit only makes some of them larger.
3. Each book makes a new counter, and visitors can invent paths. The memory grows without end.
4. A class is a number of visits, and numbers can be added. A p99 is a place in a line. If you join two lines, the places change.
5. An app that has crashed rings no bells.
