# Lesson 73: Solutions

## Easy

1. `public`, with a long time. It is the same for everybody, and changes rarely.
2. `no-store`. It is private, and must be right after a logout.
3. `public`, with a short time.
4. `private`. It belongs only to her, but her own browser may keep it for a while.

## Medium

`my_lock.py`:

```python
from threading import Lock

from lessons.lesson_73_stampede.library import Database, Memory, crowd

only_one = Lock()


def best_books(memory: Memory, database: Database) -> str:
    found = memory.get("best")
    if found is not None:
        return found
    with only_one:
        answer = database.best_books()
        memory.set("best", answer, 60)
        return answer


if __name__ == "__main__":
    memory, database = Memory(), Database()
    waited = crowd(lambda: best_books(memory, database), visitors=10)
    print("questions:", database.asked)
    print(f"longest wait: {waited:.1f} s")
```

10 questions, and the last visitor waits 2 seconds. All ten had looked **before** the lock, and had found nothing. Now they ask one after another. It is worse than without a lock.

## Hard

`my_stale.py`:

```python
import time
from collections.abc import Callable
from threading import Lock


class FreshEnough:
    def __init__(self, fresh: float) -> None:
        self.fresh = fresh
        self.lock = Lock()
        self.answer: str | None = None
        self.made_at = 0.0

    def is_fresh(self) -> bool:
        young = time.monotonic() - self.made_at < self.fresh
        return self.answer is not None and young

    def get(self, make: Callable[[], str]) -> str:
        if self.is_fresh():
            return self.answer
        # Whoever has an old answer in the hand need not wait for the lock.
        nothing_yet = self.answer is None
        if not self.lock.acquire(blocking=nothing_yet):
            return self.answer
        try:
            if not self.is_fresh():
                self.answer = make()
                self.made_at = time.monotonic()
            return self.answer
        finally:
            self.lock.release()
```

`test_my_stale.py`:

```python
import time

from lessons.lesson_73_stampede.library import crowd
from lessons.lesson_73_stampede.my_stale import FreshEnough


def test_one_works_and_nobody_else_waits() -> None:
    calls = []
    waited = []

    def make() -> str:
        calls.append("asked")
        time.sleep(0.2)
        return "new"

    answers = FreshEnough(fresh=60)
    answers.answer = "old"
    answers.made_at = time.monotonic() - 100

    def visit() -> None:
        start = time.perf_counter()
        answers.get(make)
        waited.append(time.perf_counter() - start)

    crowd(visit, visitors=10)
    assert calls == ["asked"]
    assert sum(one < 0.1 for one in waited) == 9
    assert answers.get(make) == "new"


def test_the_first_answer_is_worth_waiting_for() -> None:
    answers = FreshEnough(fresh=60)
    crowd(lambda: answers.get(lambda: "first"), visitors=5)
    assert answers.answer == "first"
```

This way has a name: **stale-while-revalidate**. "Stale" means "no longer fresh".

## Quiz

1. A popular answer expires, and all visitors ask the database at the same moment.
2. Somebody else may have made the answer while we were waiting. Otherwise everybody makes it again.
3. "Your copy is still right." The page itself is not sent.
4. A cache between you and the visitors may give a private page to other people.
5. You cannot. The browsers do not ask. You can only use a new address, or wait. So begin with short times.
