# Lesson 25: Solutions

## Easy

```sql
SELECT title FROM books WHERE author = 'Jane Austen' ORDER BY title;
SELECT title, copies FROM books WHERE copies >= 1;
SELECT count(*) FROM books;
SELECT title FROM books ORDER BY copies DESC LIMIT 1;
```

1. Emma and Persuasion
2. Emma with 2, and Dune with 4
3. 3
4. Dune

Here `'Jane Austen'` may stand in the command, because **you** wrote it. As soon as a value comes from a visitor, use a `?`. If two books had the most copies, the last question would show only one of them.

## Medium

`my_members.py`:

```python
import sqlite3

MAKE_MEMBERS = """
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL CHECK (name <> ''),
    email TEXT NOT NULL UNIQUE
) STRICT
"""


def add_member(db: sqlite3.Connection, name: str, email: str) -> int:
    with db:
        cursor = db.execute(
            "INSERT INTO members (name, email) VALUES (?, ?)", (name, email)
        )
    return cursor.lastrowid


def find_member(db: sqlite3.Connection, email: str) -> tuple | None:
    question = "SELECT id, name, email FROM members WHERE email = ?"
    return db.execute(question, (email,)).fetchone()
```

`test_my_members.py`:

```python
import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from lessons.lesson_25_sql.my_members import MAKE_MEMBERS, add_member, find_member


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute(MAKE_MEMBERS)
        yield connection


def test_a_member_can_be_found_again(db: sqlite3.Connection) -> None:
    number = add_member(db, "Asha", "asha@example.com")
    assert find_member(db, "asha@example.com") == (number, "Asha", "asha@example.com")


def test_an_email_address_is_used_once(db: sqlite3.Connection) -> None:
    add_member(db, "Asha", "asha@example.com")
    with pytest.raises(sqlite3.IntegrityError):
        add_member(db, "Ravi", "asha@example.com")


def test_an_empty_name_is_refused(db: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        add_member(db, "", "asha@example.com")
```

For SQLite, `asha@example.com` and `Asha@example.com` are two different texts. You could write every address in small letters before you save it.

## Hard

`my_loans.py`:

```python
import sqlite3


def take_copy(db: sqlite3.Connection, book_id: int) -> bool:
    with db:
        cursor = db.execute(
            "UPDATE books SET copies = copies - 1 WHERE id = ? AND copies > 0",
            (book_id,),
        )
    return cursor.rowcount == 1
```

`test_my_loans.py`:

```python
from contextlib import closing

from lessons.lesson_25_sql.my_loans import take_copy
from lessons.lesson_25_sql.step3_better import add_book, open_library


def test_the_last_copy_can_be_taken_once() -> None:
    with closing(open_library(":memory:")) as db:
        number = add_book(db, "111", "Emma", "Jane Austen", 1)
        assert take_copy(db, number)
        assert not take_copy(db, number)


def test_a_missing_book_cannot_be_taken() -> None:
    with closing(open_library(":memory:")) as db:
        assert not take_copy(db, 99)
```

With two steps, both members could read "one copy left" before either of them changes it. Then both take the same last copy. With one `UPDATE`, looking and changing are one step. Lesson 39 looks at this in detail.

## Quiz

1. The column that names a row. Two books may have the same title, and a title may be corrected.
2. The change is lost when the connection closes.
3. With a `?`, the value travels separately, and can never become a command. Glued text is read as a part of the command.
4. It sets **every** book to 0, because there is no `WHERE`.
5. Not everything goes through the API. An import script or a mistake in our code could write bad data. The table is the last guard.
