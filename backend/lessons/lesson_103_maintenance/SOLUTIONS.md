# Lesson 103: Solutions

## Easy

1. No. It repeats every mistake at once.
2. Only half of one. It helps after a wrong `DELETE`, but not if the disk dies.
3. Perhaps. You will know when you have loaded it.
4. No. The books and members are not in there. But you need the code as well.

## Medium

`my_rotation.py`:

```python
from datetime import date, timedelta


def keep(days: list[date], today: date) -> set[date]:
    recent = {day for day in days if timedelta(0) <= today - day < timedelta(days=14)}
    this_month = today.year * 12 + today.month
    first_of: dict[int, date] = {}
    for day in sorted(days):
        month = day.year * 12 + day.month
        if this_month - 12 < month <= this_month:
            first_of.setdefault(month, day)
    kept = recent | set(first_of.values())
    # Never delete the last one, however old it is.
    return kept or {max(days)} if days else set()
```

`test_my_rotation.py`:

```python
from datetime import date, timedelta

from lessons.lesson_103_maintenance.my_rotation import keep

TODAY = date(2026, 5, 20)


def test_two_years_of_backups() -> None:
    days = [TODAY - timedelta(days=number) for number in range(730)]
    kept = keep(days, TODAY)
    assert {TODAY - timedelta(days=number) for number in range(14)} <= kept
    assert date(2026, 5, 6) not in kept
    assert date(2026, 5, 1) in kept
    assert date(2025, 6, 1) in kept
    assert date(2025, 5, 1) not in kept
    assert len(kept) == 14 + 12


def test_the_first_one_may_be_late_in_the_month() -> None:
    assert date(2026, 3, 9) in keep([date(2026, 3, 9), date(2026, 3, 11)], TODAY)


def test_the_last_one_never_goes() -> None:
    old = [date(2020, 1, 1), date(2020, 1, 2)]
    assert keep(old, TODAY) == {date(2020, 1, 2)}
    assert keep([], TODAY) == set()
```

Without the last line, it would keep nothing, and a clean-up would delete everything that you still have. A function that deletes must be careful when something looks strange. Our `backup.sh` deletes only after a new backup has worked, for the same reason.

## Hard

`my_guard.py`:

```python
from datetime import UTC, datetime, timedelta
from pathlib import Path

OLDEST = timedelta(hours=26)


def time_of(file: Path) -> datetime:
    text = file.stem.removeprefix("library-")
    return datetime.strptime(text, "%Y-%m-%dT%H-%M-%S").replace(tzinfo=UTC)


def problem(folder: Path, now: datetime) -> str | None:
    files = sorted(folder.glob("library-*.dump"))
    if not files:
        return "there is no backup"
    newest = files[-1]
    age = now - time_of(newest)
    if age < timedelta(0):
        return "the newest backup is from the future. Is the clock wrong?"
    if age > OLDEST:
        return f"the newest backup is {age.total_seconds() / 3600:.0f} hours old"
    if len(files) > 1 and newest.stat().st_size < files[-2].stat().st_size / 2:
        return "the newest backup is much smaller than the one before"
    return None
```

`test_my_guard.py`:

```python
from datetime import UTC, datetime, timedelta
from pathlib import Path

from lessons.lesson_103_maintenance.my_guard import problem

NOW = datetime(2026, 5, 4, 12, tzinfo=UTC)


def add(folder: Path, hours: int, size: int = 1_000) -> None:
    name = (NOW - timedelta(hours=hours)).strftime("library-%Y-%m-%dT%H-%M-%S.dump")
    (folder / name).write_bytes(b"x" * size)


def test_all_is_well(tmp_path: Path) -> None:
    add(tmp_path, 33)
    add(tmp_path, 9)
    assert problem(tmp_path, NOW) is None


def test_problems(tmp_path: Path) -> None:
    assert "no backup" in (problem(tmp_path, NOW) or "")
    add(tmp_path, 30)
    assert "30 hours" in (problem(tmp_path, NOW) or "")
    add(tmp_path, 9, size=10)
    assert "smaller" in (problem(tmp_path, NOW) or "")
    add(tmp_path, -5)
    assert "future" in (problem(tmp_path, NOW) or "")
```

26 and not 24: a backup does not end at exactly the same minute each night. A bell that rings for nothing is soon ignored.

Let the guard run on the **other** computer, the one that fetches the backups. Then it also notices if the copying has stopped.

## Quiz

1. It destroyed the good backup of the night before, and still said "backup done".
2. If the file is bad, you would have lost both: the library and the backup.
3. Everything since the backup: all loans, reviews and new members of this day.
4. If something breaks, you know the reason at once.
5. You load it into an empty database, and look whether the right data is in there. Each month, and not only once.
