# Lesson 48: Solutions

## Easy

1. No. 40,000 rows are few. It needs an index.
2. Yes, by day or by week. All reports name the date, and old data goes in whole boxes.
3. No. These questions do not name the date, so they would read all parts. An index on `member_id` is right.

## Medium

`my_warning.py`:

```python
from datetime import date

from sqlalchemy import Engine, inspect

from lessons.lesson_48_partitioning.step1_works import next_month, part_name


def months_ready(engine: Engine, today: date) -> int:
    names = set(inspect(engine).get_table_names())
    month = next_month(today.replace(day=1))
    ready = 0
    while part_name(month) in names:
        ready += 1
        month = next_month(month)
    return ready
```

`test_my_warning.py`:

```python
from datetime import date

from sqlalchemy import Engine

from lessons.lesson_48_partitioning.library import do
from lessons.lesson_48_partitioning.my_warning import months_ready
from lessons.lesson_48_partitioning.step1_works import create


def test_the_months_that_are_ready(postgres: Engine) -> None:
    create(postgres, date(2025, 1, 1), months=12)
    assert months_ready(postgres, date(2025, 10, 10)) == 2
    assert months_ready(postgres, date(2025, 12, 31)) == 0
    do(postgres, "DROP TABLE visits_2025_11")  # a gap
    assert months_ready(postgres, date(2025, 10, 10)) == 0
```

## Hard

`my_archive.py`:

```python
import csv
from datetime import date
from pathlib import Path

from sqlalchemy import Engine, text

from lessons.lesson_48_partitioning.step1_works import part_name


def archive(engine: Engine, month: date, folder: Path) -> int:
    name = part_name(month)
    unfinished = folder / f"{name}.csv.part"
    written = 0
    with engine.begin() as connection:
        # Nobody may add a visit between the copy and the DROP. Reading is allowed.
        connection.execute(text(f"LOCK TABLE {name} IN SHARE MODE"))
        rows = connection.execute(
            text(f"SELECT id, visited_on, member_id FROM {name} ORDER BY id"),
            execution_options={"yield_per": 1_000},
        )
        with unfinished.open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(["id", "visited_on", "member_id"])
            for row in rows:
                writer.writerow(row)
                written += 1
        unfinished.replace(folder / f"{name}.csv")
        connection.execute(text(f"DROP TABLE {name}"))
    return written
```

`test_my_archive.py`:

```python
from datetime import date
from pathlib import Path

import pytest
from sqlalchemy import Engine, inspect

from lessons.lesson_48_partitioning.library import do
from lessons.lesson_48_partitioning.my_archive import archive
from lessons.lesson_48_partitioning.step1_works import create

JANUARY = date(2025, 1, 1)


def test_the_visits_are_in_the_file_and_the_part_is_gone(
    postgres: Engine, tmp_path: Path
) -> None:
    create(postgres, JANUARY, months=2)
    do(postgres, "INSERT INTO visits VALUES (1, '2025-01-05', 7), (2, '2025-02-01', 7)")
    assert archive(postgres, JANUARY, tmp_path) == 1
    lines = (tmp_path / "visits_2025_01.csv").read_text().splitlines()
    assert lines == ["id,visited_on,member_id", "1,2025-01-05,7"]
    assert not inspect(postgres).has_table("visits_2025_01")
    assert inspect(postgres).has_table("visits_2025_02")


def test_without_a_file_the_part_stays(postgres: Engine, tmp_path: Path) -> None:
    create(postgres, JANUARY, months=1)
    with pytest.raises(FileNotFoundError):
        archive(postgres, JANUARY, tmp_path / "missing")
    assert inspect(postgres).has_table("visits_2025_01")
```

First the file, then the `DROP`, then the commit. If something fails before the commit, the part is still there, because `DROP TABLE` belongs to the transaction too. At worst, you have the file **and** the part. That is the harmless side.

Others can still read this month, but not write to it. Only the `DROP` needs a strong lock, for a moment.

## Quiz

1. PostgreSQL leaves out the parts that cannot contain an answer.
2. Each part has its own index. PostgreSQL can only promise "unique" inside one part, and the date decides the part.
3. There was no part for January.
4. In the one large table, an index had found the month already.
5. Old data can be thrown away in a moment.
