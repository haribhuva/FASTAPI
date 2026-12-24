# Lesson 36: Solutions

## Easy

`add_examples` says `books added: 0`. The box was thrown away, but the books are in the volume. So they are still there.

With `--volumes`, the volume is deleted too. Then the database is made new and empty. You need `alembic upgrade head` again, and `add_examples` says `books added: 3`.

## Medium

`my_commands.py`:

```python
import tempfile

from app.practice_database import practice_database
from lessons.lesson_36_postgres.library import attempt, fill, open_sqlite

COMMANDS = [
    'SELECT count(*) FROM books WHERE title = "Emma"',
    "INSERT INTO books VALUES (1, 'Kim', 1)",
    "SELECT title FROM books ORDER BY copies LIMIT 1",
]

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder, practice_database() as postgres:
        sqlite = open_sqlite(folder)
        for engine in (sqlite, postgres):
            fill(engine)
        for command in COMMANDS:
            print(command)
            print("   SQLite:    ", attempt(sqlite, command))
            print("   PostgreSQL:", attempt(postgres, command))
        sqlite.dispose()
```

Only the first one differs. In PostgreSQL, double quotes are for **names** of tables and columns. So it looks for a column with the name Emma, and refuses. A text belongs in single quotes. SQLite finds no such column, and guesses that you meant a text. Both refuse the second command, and both answer the third with Dune.

## Hard

```python
import pytest
from sqlalchemy import Engine, text, update
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from lessons.lesson_36_postgres.library import Book, fill


def test_the_same_row_makes_ravi_wait(postgres: Engine) -> None:
    fill(postgres)
    change = update(Book).where(Book.title == "Emma").values(copies=Book.copies - 1)
    with Session(postgres) as asha, Session(postgres) as ravi:
        ravi.execute(text("SET lock_timeout = '500ms'"))
        asha.execute(change)
        with pytest.raises(OperationalError, match="lock timeout"):
            ravi.execute(change)
        ravi.rollback()
        asha.commit()
        ravi.execute(change)
        ravi.commit()
        assert ravi.get_one(Book, 1).copies == 0
```

Two changes of the **same** row must wait for each other. Otherwise one of them could be lost.

The `SET` belongs to Ravi's **connection**. Do not commit after it. A commit gives the connection back to the pool, and the next one who asks may get it. In our first try, that was Asha. Then Ravi had no limit, and the test waited forever.

## Quiz

1. The image is the packed box, as you download it. The container is a running box made from it. The volume is the store outside, and it survives.
2. Then only programs on this computer can connect.
3. SQLite locks the whole file for writing. PostgreSQL locks only the changed row.
4. A word in a number column, and a text that is longer than allowed. (Also: double quotes around a text.)
5. The password in `.env` was used only when the database was made. The server still knows the old one, and your app now sends the new one.
