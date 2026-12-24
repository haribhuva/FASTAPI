# Lesson 68: Solutions

## Easy

1. Stop. Without a check, nobody is logged in.
2. Continue, without the picture.
3. Stop, and take the loan back.
4. This one is a real decision. If we stop, nobody can log in. If we continue, somebody can guess. A good middle way: use a simple limit in the memory of the process until Redis is back.

## Medium

`my_memory.py`:

```python
from lessons.lesson_68_fail_safely.library import DoorService


class Door:
    def __init__(self, service: DoorService, seconds: float = 300) -> None:
        self.service = service
        self.seconds = seconds
        self.yes_at: dict[str, float] = {}

    def may_enter(self, name: str, now: float) -> bool:
        try:
            allowed = self.service.may_enter(name)
        except ConnectionError:
            last = self.yes_at.get(name)
            return last is not None and now - last <= self.seconds
        if allowed:
            self.yes_at[name] = now
        else:
            self.yes_at.pop(name, None)
        return allowed
```

`test_my_memory.py`:

```python
from lessons.lesson_68_fail_safely.library import DoorService
from lessons.lesson_68_fail_safely.my_memory import Door


def test_a_fresh_yes_helps_for_a_while() -> None:
    service = DoorService()
    door = Door(service)
    assert door.may_enter("libby", now=0)
    assert not door.may_enter("eve", now=0)
    service.works = False
    assert door.may_enter("libby", now=300)
    assert not door.may_enter("libby", now=301)
    assert not door.may_enter("eve", now=1)


def test_a_new_no_counts_at_once() -> None:
    service = DoorService()
    door = Door(service)
    door.may_enter("libby", now=0)
    service.allowed.clear()
    assert not door.may_enter("libby", now=1)
    service.works = False
    assert not door.may_enter("libby", now=2)
```

A librarian who was dismissed gets in for up to five more minutes, if the service fails just then. For an archive, that may be fine. For a bank, it may not be.

## Hard

`my_search.py`:

```python
import ast
from pathlib import Path

EVERYTHING = {"Exception", "BaseException"}


def is_silent(handler: ast.ExceptHandler) -> bool:
    if handler.type is not None and ast.unparse(handler.type) not in EVERYTHING:
        return False
    for line in handler.body:
        for part in ast.walk(line):
            if isinstance(part, ast.Raise):
                return False
            if isinstance(part, ast.Call) and "logger." in ast.unparse(part.func):
                return False
    return True


def find_silent(folder: Path) -> list[str]:
    return [
        f"{file.name}:{part.lineno}"
        for file in sorted(folder.rglob("*.py"))
        for part in ast.walk(ast.parse(file.read_text()))
        if isinstance(part, ast.ExceptHandler) and is_silent(part)
    ]
```

`test_my_search.py`:

```python
from pathlib import Path

from app import errors
from lessons.lesson_68_fail_safely.my_search import find_silent


def test_silent_ones_are_found(tmp_path: Path) -> None:
    code = "try:\n    work()\nexcept {}:\n    {}\n"
    for name, kind, answer in (
        ("a", "Exception", "pass"),
        ("b", "ValueError", "pass"),
        ("c", "Exception", "logger.error('no')"),
        ("d", "Exception", "raise"),
    ):
        (tmp_path / f"{name}.py").write_text(code.format(kind, answer))
    assert find_silent(tmp_path) == ["a.py:3"]


def test_this_lesson_has_the_famous_one_and_our_app_has_none() -> None:
    found = find_silent(Path(__file__).parent)
    assert [place.split(":")[0] for place in found] == ["step1_works.py"]
    assert find_silent(Path(errors.__file__).parent) == []
```

Ruff knows a similar rule: `uv run ruff check --select BLE001 app`.

## Quiz

1. If something fails, the answer is no, and the door stays closed.
2. The money was taken with a first commit. The fine should have been deleted with a second one, but in between, the printer failed.
3. A printed paper cannot be taken back. If the commit failed after the printing, she would have a receipt for a payment that does not exist.
4. If the check itself is broken, this line decides who gets in. It is easy to write the wrong thing there.
5. If the app opens on doubt, the attacker only has to make a doubt.
