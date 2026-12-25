# Lesson 94: Solutions

## Easy

1. Code. The steps are known.
2. One call.
3. An agent, or better: `POST /assistant` with few tools.
4. Code. A model must not calculate money.

## Medium

`my_tool.py`:

```python
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, ValidationError

from app.llm import Tool

Day = Literal[
    "monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"
]


class OpeningHours(BaseModel):
    model_config = ConfigDict(extra="forbid")

    day: Day


TOOL = Tool("opening_hours", "When is the library open on this day?", OpeningHours)


def use(inputs: dict[str, Any]) -> str:
    try:
        checked = OpeningHours.model_validate(inputs)
    except ValidationError:
        return "No such tool or inputs."
    return "closed" if checked.day == "sunday" else "10:00 to 18:00"
```

## Hard

`my_clock.py`:

```python
import time
from collections.abc import Callable, Iterable


class Clock:
    def __init__(
        self, seconds: float, now: Callable[[], float] = time.monotonic
    ) -> None:
        self.now = now
        self.end = now() + seconds

    def check(self) -> None:
        if self.now() >= self.end:
            raise TimeoutError


def run(steps: Iterable[Callable[[], str]], clock: Clock) -> list[str]:
    results = []
    for step in steps:
        clock.check()
        results.append(step())
    return results
```

`test_my_tools.py`:

```python
import pytest

from lessons.lesson_94_tools.my_clock import Clock, run
from lessons.lesson_94_tools.my_tool import use


def test_the_tool() -> None:
    assert use({"day": "sunday"}) == "closed"
    assert use({"day": "monday"}) == "10:00 to 18:00"
    for bad in ({"day": "someday"}, {}, {"day": "monday", "member_id": 2}):
        assert use(bad) == "No such tool or inputs."


def test_the_clock() -> None:
    time = [0.0]

    def step() -> str:
        time[0] += 20
        return "done"

    clock = Clock(30, now=lambda: time[0])
    with pytest.raises(TimeoutError):
        run([step] * 4, clock)
    assert time == [40]  # two steps ran, and the third one did not begin
    assert run([step], Clock(30, now=lambda: time[0])) == ["done"]
```

We look at the clock only between the steps. While a step runs, our code waits inside of it. So each step also needs its own limit, such as the 20 seconds in `app/llm.py`.

## Quiz

1. Our app. The model only asks for it.
2. So that the model cannot even ask about somebody else.
3. Every method becomes a tool, also the dangerous ones.
4. Each round sends everything again, and "everything" grows.
5. The description of the tool.
