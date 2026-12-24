# Lesson 45: Solutions

## Easy

1. The database calculates it: `func.avg(Review.stars)`.
2. `COPY`.
3. One object. There is nothing to win here.
4. `yield_per`. Python must see each row, but only one at a time.

## Medium

`my_export.py`:

```python
import csv
from pathlib import Path

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from lessons.lesson_45_large_data.library import Visit


def export(engine: Engine, file: Path) -> int:
    question = select(Visit).order_by(Visit.id).execution_options(yield_per=1_000)
    written = 0
    with Session(engine) as session, file.open("w", newline="") as out:
        writer = csv.writer(out)
        writer.writerow(["id", "member_id", "room"])
        for visit in session.scalars(question):
            writer.writerow([visit.id, visit.member_id, visit.room])
            written += 1
    return written
```

`test_my_export.py`:

```python
from pathlib import Path

from sqlalchemy import Engine

from lessons.lesson_45_large_data.my_export import export
from lessons.lesson_45_large_data.step3_better import copy_in


def test_every_visit_is_in_the_file(postgres: Engine, tmp_path: Path) -> None:
    copy_in(postgres, 5_000)
    file = tmp_path / "visits.csv"
    assert export(postgres, file) == 5_000
    lines = file.read_text().splitlines()
    assert len(lines) == 5_001
    assert lines[1] == "1,0,Room 0"
```

There is one line more than visits: the names of the columns.

## Hard

`my_import.py`:

```python
from collections.abc import Iterable, Iterator
from itertools import batched

from sqlalchemy import Engine, insert
from sqlalchemy.orm import Session

from lessons.lesson_45_large_data.library import Base, Visit

LARGEST_NUMBER = 2_147_483_647


def read(line: str) -> dict | None:
    parts = line.strip().split(",")
    if len(parts) != 2 or not parts[0].isdecimal():
        return None
    member_id, room = int(parts[0]), parts[1]
    # PostgreSQL refuses the character \0, and one refused row would stop everything.
    if member_id > LARGEST_NUMBER or not room or "\0" in room:
        return None
    return {"member_id": member_id, "room": room}


def import_visits(engine: Engine, lines: Iterable[str]) -> tuple[int, int]:
    Base.metadata.create_all(engine)
    added = broken = 0

    def good_ones() -> Iterator[dict]:
        nonlocal broken
        for line in lines:
            facts = read(line)
            if facts is None:
                broken += 1
            else:
                yield facts

    with Session(engine) as session:
        for batch in batched(good_ones(), 1_000, strict=False):
            session.execute(insert(Visit), list(batch))
            added += len(batch)
        session.commit()
    return added, broken
```

`test_my_import.py`:

```python
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_45_large_data.library import Visit
from lessons.lesson_45_large_data.my_import import import_visits


def test_broken_lines_are_counted(postgres: Engine) -> None:
    def lines():  # noqa: ANN202
        yield "abc,Room 4"
        for number in range(2_500):
            yield f"{number},Room 4\n"
        yield from ["17", "1,2,3", "17,", "99999999999,Room 4"]

    assert import_visits(postgres, lines()) == (2_500, 5)
    with Session(postgres) as session:
        in_room_4 = select(func.count()).where(Visit.room == "Room 4")
        assert session.scalar(in_room_4) == 2_500
```

`nonlocal broken` says: change the variable of the function outside.

Leaving out lines quietly is dangerous. The school believes that everything has arrived. At least tell them **which** lines were broken, with their line numbers. For important data, refuse the whole file instead, and add nothing.

## Quiz

1. The operating system stopped it from outside, to save the computer. The program had no chance to write anything.
2. It fetches 1,000 rows, hands them out one by one, and then fetches the next. It is one question.
3. `.all()` collects all objects in a list, so the memory is full again.
4. With each commit, the program waits until the disk confirms it.
5. The checks in your Python classes, the cascades of the ORM, and the objects themselves.
