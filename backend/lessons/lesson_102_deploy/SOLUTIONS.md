# Lesson 102: Solutions

## Easy

1. A server. You learn the most, and a bad day hurts nobody.
2. A platform, with its own managed database. Somebody must still pay the bill and read the letters.
3. A managed database beside a server. But test its backup as well.

## Medium

`my_check.py`:

```python
def cookie_problem(header: str) -> str | None:
    parts = [part.strip().lower() for part in header.split(";")[1:]]
    missing = [name for name in ("secure", "httponly") if name not in parts]
    if missing:
        return f"missing: {', '.join(missing)}"
    if not {"samesite=lax", "samesite=strict"} & set(parts):
        return "SameSite must be lax or strict"
    return None
```

`test_my_check.py`:

```python
import pytest
from lessons.lesson_102_deploy.my_check import cookie_problem


@pytest.mark.parametrize(
    "header",
    [
        "a=b; Secure; HttpOnly; SameSite=Lax",
        "a=b; secure; httponly; path=/; samesite=strict",
    ],
)
def test_good(header: str) -> None:
    assert cookie_problem(header) is None


@pytest.mark.parametrize(
    "header",
    [
        "a=b",
        "a=b; HttpOnly; SameSite=lax",
        "a=b; Secure; SameSite=lax",
        "a=b; Secure; HttpOnly",
        "a=b; Secure; HttpOnly; SameSite=None",
        "secure=httponly; samesite=lax",
    ],
)
def test_bad(header: str) -> None:
    assert cookie_problem(header)
```

For this check, somebody must log in. Then the script needs a member and a password, and it changes something: there is one more login. We wanted a script that you can run at any time. And in production mode, the app refuses to start without secure cookies (lesson 60).

## Hard

`my_watchman.py`:

```python
from collections.abc import Callable

ENOUGH = 3


def watch(ask: Callable[[], bool], tell: Callable[[str], None], rounds: int) -> None:
    failures = 0
    for _ in range(rounds):
        try:
            well = ask()
        except OSError:
            well = False
        if well:
            if failures >= ENOUGH:
                tell("up again")
            failures = 0
        else:
            failures += 1
            if failures == ENOUGH:
                tell("down")
```

`test_my_watchman.py`:

```python
from lessons.lesson_102_deploy.my_watchman import watch


def told(answers: str) -> list[str]:
    """+ is well, - is not, and x is an error."""
    signs, letters = iter(answers), []

    def ask() -> bool:
        sign = next(signs)
        if sign == "x":
            raise ConnectionRefusedError
        return sign == "+"

    watch(ask, letters.append, len(answers))
    return letters


def test_a_single_failure_is_nothing() -> None:
    assert told("++-+--+-") == []


def test_down_once_and_up_once() -> None:
    assert told("+-x-----++") == ["down", "up again"]


def test_twice() -> None:
    assert told("---+---") == ["down", "up again", "down"]
```

One failure can be a small hole in the network. If the bell rings for nothing, soon nobody listens to it.

It must **not** run on the server. If the server is dead, the watchman is dead, too. It can run on another computer, or you use one of the services that do this.

## Quiz

1. Whether strangers can do more than they should.
2. On the server, the inner doors are open for itself. Only from outside do you see what strangers see.
3. Docker publishes ports around `ufw`. Perhaps somebody has deleted the `127.0.0.1:` in `compose.yaml`.
4. For example: `/docs` is open, headers are missing, the database can be reached, or a password is weak. The lock says only that the way is encrypted, and to whom it leads.
5. The accident does not wait until you have time. And on the first day, a restore is quick and harmless, because there is hardly any data.
