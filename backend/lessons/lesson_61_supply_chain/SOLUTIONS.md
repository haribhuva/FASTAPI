# Lesson 61: Solutions

## Easy

1. Yes. The fingerprint of the new file is another one.
2. No. `uv` writes the hash of the **wrong** package into the lock file. The seal is right, the box is wrong.
3. No. The file is unchanged. `uv audit` helps here.
4. No. The upgrade writes new hashes. Look at what has changed, and wait some days with new versions.

## Medium

`my_changes.py`:

```python
from lessons.lesson_61_supply_chain.step1_works import locked


def changes(old: dict[str, str], new: dict[str, str]) -> list[str]:
    found = [f"new: {name} {new[name]}" for name in new.keys() - old.keys()]
    found += [f"gone: {name}" for name in old.keys() - new.keys()]
    found += [
        f"{name} {old[name]} -> {new[name]}"
        for name in old.keys() & new.keys()
        if old[name] != new[name]
    ]
    return sorted(found)


def our_versions() -> dict[str, str]:
    return {name: package["version"] for name, package in locked().items()}
```

`old.keys() & new.keys()` are the names that are in both.

`test_my_changes.py`:

```python
from lessons.lesson_61_supply_chain.my_changes import changes, our_versions


def test_all_three_kinds_of_changes() -> None:
    old = {"fastapi": "0.168.3", "oldpackage": "2.0", "ruff": "0.17.8"}
    new = {"fastapi": "0.168.4", "evilpackage": "1.0", "ruff": "0.17.8"}
    assert changes(old, new) == [
        "fastapi 0.168.3 -> 0.168.4",
        "gone: oldpackage",
        "new: evilpackage 1.0",
    ]


def test_our_real_lock_file() -> None:
    ours = our_versions()
    assert changes(ours, ours) == []
    assert changes(ours, ours | {"fastapi": "99"}) == [
        f"fastapi {ours['fastapi']} -> 99"
    ]
```

## Hard

`my_guests.py`:

```python
from lessons.lesson_61_supply_chain.step1_works import chosen, locked


def needs(package: dict) -> set[str]:
    """What this package brings along directly."""
    lists = [package.get("dependencies", [])]
    lists += package.get("optional-dependencies", {}).values()
    return {entry["name"] for entries in lists for entry in entries}


def everything_from(name: str, packages: dict[str, dict]) -> set[str]:
    """Follow the needs, and the needs of the needs, until nothing new comes."""
    seen: set[str] = set()
    waiting = [name]
    while waiting:
        current = waiting.pop()
        if current not in seen:
            seen.add(current)
            waiting += needs(packages[current])
    return seen


def brought_by(name: str) -> set[str]:
    packages = locked()
    return {ours for ours in chosen() if name in everything_from(ours, packages)}
```

`test_my_guests.py`:

```python
from lessons.lesson_61_supply_chain.my_guests import brought_by


def test_who_has_brought_cffi() -> None:
    assert brought_by("cffi") == {"cryptography", "pwdlib"}


def test_we_have_chosen_it_ourselves() -> None:
    assert "fastapi" in brought_by("fastapi")
```

`seen` is important. Without it, two packages that need each other would keep us busy for ever.

## Quiz

1. All rights that the app has.
2. It proves that the content is the same as before. It does not prove that the content is good.
3. Holes are found later, in code that has not changed.
4. It stops with an error, and changes nothing.
5. A list of all parts of a program, in a form that other programs can read.
