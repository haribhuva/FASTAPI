# Lesson 76: Solutions

## Easy

| | live | ready |
|---|---|---|
| 1. The database is restarted | yes | no |
| 2. All helper threads hang | no answer, so: no | no answer, so: no |
| 3. Redis is gone | yes | yes |
| 4. Still starting | yes, or the guard kills it before it is finished | no |

Number 2 works because `live` is a normal `def`, and needs a helper thread too.

## Medium

`my_search.py`:

```python
import json


def slowest(lines: list[str], number: int = 3) -> list[str]:
    visits = []
    for line in lines:
        try:
            facts = json.loads(line)
        except ValueError:
            continue
        if isinstance(facts, dict) and "ms" in facts:
            visits.append((facts["ms"], facts["request_id"]))
    return [request for _, request in sorted(visits, reverse=True)[:number]]
```

`test_my_search.py`:

```python
from lessons.lesson_76_logs_health.library import VISITS
from lessons.lesson_76_logs_health.my_search import slowest
from lessons.lesson_76_logs_health.step3_better import line


def test_the_slowest_come_first() -> None:
    dirty = ["Traceback (most recent call last):", '{"message": "started"}', "7"]
    lines = dirty + [line(visit) for visit in VISITS]
    assert slowest(lines, 2) == ["a4", "a5"]
```

## Hard

`my_guard.py`:

```python
from lessons.lesson_76_logs_health.library import Guard


class CalmGuard(Guard):
    def __init__(self, *arguments, **options) -> None:  # noqa: ANN002, ANN003
        super().__init__(*arguments, **options)
        self.failures: dict[int, int] = {}

    def look(self) -> int:
        for number, copy in enumerate(self.copies):
            if self.alive(copy):
                self.failures[number] = 0
                continue
            self.failures[number] = self.failures.get(number, 0) + 1
            if self.failures[number] == 3:
                copy.starts += 1
                self.failures[number] = 0
        return sum(self.ready(copy) for copy in self.copies)
```

`test_my_guard.py`:

```python
from lessons.lesson_76_logs_health.library import Copy, Database
from lessons.lesson_76_logs_health.my_guard import CalmGuard


def test_only_three_failures_in_a_row_count() -> None:
    copy = Copy(Database())
    answers = iter([False, False, True, False, False, False, False, False])
    guard = CalmGuard([copy], alive=lambda _: next(answers), ready=lambda _: True)
    for _ in range(5):
        guard.look()
    assert copy.starts == 1
    guard.look()
    assert copy.starts == 2
    guard.look()
    guard.look()
    assert copy.starts == 2
```

`*arguments, **options` means: take whatever comes, and hand it on to the class above.

## Quiz

1. A program can then ask exactly: status = 500. In a sentence, it cannot know which 500 is meant.
2. If the database has a break, all copies are thrown away and started again, for nothing.
3. If the app is stuck, no answer comes. The answer itself is the proof.
4. The app also works without Redis, only slower.
5. Everybody can ask. An attacker would learn what is broken, and what we use.
