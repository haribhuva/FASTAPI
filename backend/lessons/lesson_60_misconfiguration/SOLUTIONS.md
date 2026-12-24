# Lesson 60: Solutions

## Easy

1. No. Visitors can read parts of our code and our paths.
2. Yes.
3. No. Everybody can read the example file.
4. Yes. We find the number in our own log.

## Medium

`my_rule.py`:

```python
from lessons.lesson_60_misconfiguration.library import Settings
from lessons.lesson_60_misconfiguration.step3_better import problems


class MySettings(Settings):
    backup_days: int = 0


def my_problems(settings: MySettings) -> list[str]:
    found = problems(settings)
    if settings.environment == "production" and settings.backup_days < 7:
        found.append("backup_days must be at least 7")
    return found
```

`test_my_rule.py`:

```python
import pytest

from lessons.lesson_60_misconfiguration.my_rule import MySettings, my_problems
from lessons.lesson_60_misconfiguration.test_lesson import GOOD


@pytest.mark.parametrize(("days", "count"), [(0, 1), (6, 1), (7, 0)])
def test_backups_are_kept_for_a_week(days: int, count: int) -> None:
    assert len(my_problems(MySettings(**GOOD, backup_days=days))) == count


def test_on_your_own_computer_there_is_no_rule() -> None:
    assert my_problems(MySettings(backup_days=0)) == []
```

## Hard

`my_look.py`:

```python
from fastapi.testclient import TestClient


def look(client: TestClient) -> list[str]:
    found = []
    if client.get("/docs").status_code != 404:
        found.append("/docs is open")
    if client.get("/").headers.get("X-Content-Type-Options") != "nosniff":
        found.append("no nosniff header")
    if ".py" in client.get("/nothing-here").text:
        found.append("a missing page shows code")
    return found
```

`test_my_look.py`:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.main import app
from lessons.lesson_60_misconfiguration.my_look import look


def test_our_app_shows_only_its_docs() -> None:
    client = TestClient(app, base_url="https://localhost")
    assert look(client) == ["/docs is open"]


def test_an_empty_app_has_no_headers() -> None:
    assert look(TestClient(FastAPI())) == ["/docs is open", "no nosniff header"]
```

With `LIBRARY_ENVIRONMENT=production`, `/docs` is gone too.

A look from the outside does not find a weak password, a missing backup, or a rule that is missing for only some members.

## Quiz

1. It shows our code, our paths, and which packages we use.
2. Nobody reads the warning, and the hole stays open.
3. It will stand in a log, and many people and programs read logs.
4. An attacker can guess the routes. Each route needs its own rule.
5. The safe one.
