# Lesson 75: Solutions

## Easy

1. An empty cover with the title on it.
2. The best books of everybody, or simply nothing.
3. This one is different. If we cannot check it, we must **refuse** (lesson 68: fail safely). Say honestly that it does not work at the moment.
4. The loan succeeds. The email must be sent later, so it must be saved somewhere. That is lesson 83.

## Medium

`my_fuse.py`:

```python
from app.breaker import Breaker


class TellingBreaker(Breaker):
    def state(self) -> str:
        with self.lock:
            if self.failures < self.most_failures:
                return "closed"
            return "open" if self.clock() < self.rest_until else "half-open"
```

`test_my_fuse.py`:

```python
from app.test_breaker import Clock
from lessons.lesson_75_breaker.my_fuse import TellingBreaker


def test_all_three_states() -> None:
    clock = Clock()
    breaker = TellingBreaker(failures=2, rest=10, clock=clock)
    assert breaker.state() == "closed"
    breaker.failed()
    breaker.failed()
    assert breaker.state() == "open"
    clock.now += 10
    assert breaker.state() == "half-open"
    assert breaker.state() == "half-open"  # looking changes nothing
    assert breaker.may_ask()
    assert breaker.state() == "open"  # somebody is trying it now
    breaker.worked()
    assert breaker.state() == "closed"
```

## Hard

`my_patient.py`:

```python
import time
from collections.abc import Callable

from app.breaker import Breaker


class PatientBreaker(Breaker):
    def __init__(
        self,
        failures: int = 5,
        rest: float = 10,
        longest: float = 60,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        super().__init__(failures, rest, clock)
        self.first_rest = rest
        self.longest = longest

    def worked(self) -> None:
        super().worked()
        self.rest = self.first_rest

    def failed(self) -> bool:
        # The fuse was open already, so this was the one try after a rest.
        if self.failures >= self.most_failures:
            self.rest = min(self.rest * 2, self.longest)
        return super().failed()
```

`test_my_patient.py`:

```python
from app.test_breaker import Clock
from lessons.lesson_75_breaker.my_patient import PatientBreaker


def test_the_rest_grows_and_goes_back() -> None:
    clock = Clock()
    breaker = PatientBreaker(failures=1, rest=10, longest=60, clock=clock)
    rests = []
    for _ in range(5):
        breaker.failed()
        rests.append(breaker.rest_until - clock.now)
        clock.now = breaker.rest_until
        assert breaker.may_ask()
    assert rests == [10, 20, 40, 60, 60]
    breaker.worked()
    breaker.failed()
    assert breaker.rest_until - clock.now == 10
```

A weakness: if several visitors ask at the first moment and all fail, the rest grows several times at once. In the real world, you would count only the one try.

## Quiz

1. The time limit ends the waiting of **one** visitor. The breaker remembers the failures, and saves the others from waiting at all.
2. If all came at once, they would all wait again, and perhaps run the helper over just when it gets up.
3. SIGTERM asks the program to end, and it can clear up. SIGKILL ends it at once.
4. Otherwise SIGKILL comes while the app is still waiting politely. Then the connections are cut, and the clearing up never happens.
5. Without it, nothing works. There is no page that we could show instead.
