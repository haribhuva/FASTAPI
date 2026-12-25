# Lesson 74: Solutions

## Easy

1. Yes. A `GET` changes nothing.
2. No. Perhaps the book was lent, and only the answer was lost. A repetition could lend a second one.
3. Yes. The same key never lends twice (lesson 40).
4. No. The input is wrong, and stays wrong.
5. No. Tell the visitor now that it does not work, instead of after five seconds.

## Medium

`my_wait.py`:

```python
import random

MOST = 60.0


def next_wait(planned: float, retry_after: str | None) -> float:
    if retry_after is None or not retry_after.isdecimal():
        return min(planned, MOST)
    return min(float(retry_after) + random.uniform(0, 1), MOST)
```

`test_my_wait.py`:

```python
from lessons.lesson_74_retries.my_wait import next_wait


def test_without_the_header() -> None:
    assert next_wait(0.3, None) == 0.3


def test_never_too_early() -> None:
    assert all(5 <= next_wait(0.3, "5") <= 6 for _ in range(100))


def test_nonsense_is_ignored() -> None:
    assert next_wait(0.3, "soon") == 0.3


def test_not_for_ever() -> None:
    assert next_wait(0.3, "86400") == 60
```

The server tells **everybody** the same time. Without chance, all of them come back at the same moment.

(The header may also hold a date. A complete solution would read that too.)

## Hard

`my_budget.py`:

```python
class RetryBudget:
    def __init__(self, share: float = 0.1, most: float = 10) -> None:
        self.share = share
        self.most = most
        self.tokens = most

    def request(self) -> None:
        self.tokens = min(self.most, self.tokens + self.share)

    def may_retry(self) -> bool:
        if self.tokens < 1:
            return False
        self.tokens -= 1
        return True
```

`test_my_budget.py`:

```python
from lessons.lesson_74_retries.my_budget import RetryBudget


def test_the_box_holds_ten() -> None:
    budget = RetryBudget()
    for _ in range(100):
        budget.request()
    assert sum(budget.may_retry() for _ in range(50)) == 10
    for _ in range(1_000):
        budget.request()
    assert sum(budget.may_retry() for _ in range(50)) == 10
```

Both times 10, because the box holds no more. In a small trouble, all tries are allowed. In a large one, the box is empty at once, and the app stops making the trouble larger.

With helper threads, this class would need a `Lock`, like the buckets in lesson 52.

## Quiz

1. You do not notice it. You wait, and hold a thread or a connection.
2. Backoff: the breaks between the tries grow. Jitter: each break contains some chance.
3. All visitors began at the same moment, and all had the same breaks. So they also came back together.
4. The question may have arrived and may have been carried out. Only the answer was lost.
5. 3 × 3 × 3 = 27.
