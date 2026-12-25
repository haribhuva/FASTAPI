# Lesson 80: Solutions

## Easy

1. Safe. The old version does not know the table, and does not miss it.
2. Not safe. The old copies fail at once. Delete it in the next release.
3. Safe.
4. Not safe. The old version does not fill in this column, so it cannot save anything any more. Give it a default, or let it be empty at first.
5. Not safe. For one of the two versions, the name is always wrong. Do it in three releases.

## Medium

`my_order.py`:

```python
import math


def best_order(checks: dict[str, tuple[float, float]]) -> list[str]:
    def price(name: str) -> float:
        seconds, chance = checks[name]
        return seconds / chance if chance else math.inf

    return sorted(checks, key=price)
```

`test_my_order.py`:

```python
from lessons.lesson_80_release.my_order import best_order


def test_quick_and_suspicious_first() -> None:
    checks = {
        "never fails": (1, 0),
        "image": (60, 0.02),
        "tests": (120, 0.3),
        "style": (2, 0.2),
    }
    assert best_order(checks) == ["style", "tests", "image", "never fails"]
```

The tests take longer than the image, but they find much more. So they come first. And a check that never fails: do you still need it?

## Hard

`my_canary.py`:

```python
from lessons.lesson_80_release.library import Copy, Door, ask


def release_carefully(door: Door, version: str, port: int) -> bool:
    new = Copy(version, port)
    if not new.is_ready():
        new.stop()
        return False
    old = door.copies
    door.copies = [*old, new]
    if any(ask(port).startswith("error") for _ in range(20)):
        door.copies = old
        new.stop()
        return False
    door.copies = [new]
    for copy in old:
        copy.stop()
    return True
```

`test_my_canary.py`:

```python
from lessons.lesson_80_release.library import Copy, Crowd, Door
from lessons.lesson_80_release.my_canary import release_carefully


def test_both_versions_answer_and_nobody_is_lost() -> None:
    door = Door()
    door.copies = [Copy("1", 8850)]
    assert door.copies[0].is_ready()
    with Crowd(door) as crowd:
        assert release_carefully(door, "2", 8851)
    door.copies[0].stop()
    assert set(crowd.count()) == {"1", "2"}
```

This way is called a **canary release**. Miners once took a canary with them. If the air was bad, the bird noticed it first. In real life, you would watch the metrics of the new copy for some minutes (lesson 77), and not only ask 20 times.

## Quiz

1. CI: continuous integration, check each change by machine. CD: continuous delivery or deployment, also put it in place by machine.
2. For a while, both run at the same time with the same database. And you can go back.
3. It is taken away. The old copies go on, and no visitor notices anything.
4. For a while, there are twice as many copies, and each one has its own pool.
5. There are fewer changes that could be guilty, and it is easier to go back.
