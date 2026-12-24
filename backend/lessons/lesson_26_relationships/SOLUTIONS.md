# Lesson 26: Solutions

## Easy

```sql
SELECT books.title
FROM loans
JOIN members ON members.id = loans.member_id
JOIN books ON books.id = loans.book_id
WHERE members.name = 'Asha'
ORDER BY books.title;

SELECT members.name, count(loans.id) AS loans
FROM members
LEFT JOIN loans ON loans.member_id = members.id
GROUP BY members.id
ORDER BY members.id;

SELECT books.title
FROM books
LEFT JOIN loans ON loans.book_id = books.id
WHERE loans.id IS NULL
ORDER BY books.title;
```

1. Dune and Emma
2. Asha has 2, and Ravi has 1. With a normal `JOIN`, the answer would look the same today, because both have loans. The `LEFT JOIN` also shows a member without any.
3. Kim. Where no loan fits, all columns of `loans` are `NULL`. So we keep exactly the books without a partner.

## Medium

1. For example: Mr Rao gets a new phone number, and only one row is changed. Or Asha leaves the music course, and with her row, the phone number of Ms Lee disappears. Or a new course without students cannot be written down.
2. and 3.:

```sql
CREATE TABLE students (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
) STRICT;

CREATE TABLE teachers (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL
) STRICT;

CREATE TABLE courses (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    teacher_id INTEGER NOT NULL REFERENCES teachers (id)
) STRICT;

CREATE TABLE grades (
    student_id INTEGER NOT NULL REFERENCES students (id),
    course_id INTEGER NOT NULL REFERENCES courses (id),
    grade INTEGER NOT NULL,
    PRIMARY KEY (student_id, course_id)
) STRICT;
```

The grade is a fact about a student **in a course**. So it belongs in the table in between. The pair as the primary key allows only one grade for each course. If a student may join before there is a grade, leave out the `NOT NULL` of `grade`.

## Hard

`my_authors.py`:

```python
import sqlite3

MAKE_TABLES = """
CREATE TABLE books (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL
) STRICT;

CREATE TABLE authors (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
) STRICT;

CREATE TABLE book_authors (
    book_id INTEGER NOT NULL REFERENCES books (id) ON DELETE CASCADE,
    author_id INTEGER NOT NULL REFERENCES authors (id),
    PRIMARY KEY (book_id, author_id)
) STRICT;
"""

BOOKS_OF_AN_AUTHOR = """
SELECT books.title
FROM book_authors
JOIN books ON books.id = book_authors.book_id
JOIN authors ON authors.id = book_authors.author_id
WHERE authors.name = ?
ORDER BY books.title
"""


def books_of(db: sqlite3.Connection, name: str) -> list[str]:
    return [row[0] for row in db.execute(BOOKS_OF_AN_AUTHOR, (name,))]
```

`test_my_authors.py`:

```python
import sqlite3
from collections.abc import Iterator
from contextlib import closing

import pytest

from lessons.lesson_26_relationships.my_authors import MAKE_TABLES, books_of


@pytest.fixture
def db() -> Iterator[sqlite3.Connection]:
    with closing(sqlite3.connect(":memory:")) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(MAKE_TABLES)
        connection.execute("INSERT INTO books VALUES (1, 'Good Omens'), (2, 'Mort')")
        connection.execute(
            "INSERT INTO authors VALUES (1, 'Terry Pratchett'), (2, 'Neil Gaiman')"
        )
        connection.execute("INSERT INTO book_authors VALUES (1, 1), (1, 2), (2, 1)")
        yield connection


def test_each_author_has_their_own_books(db: sqlite3.Connection) -> None:
    assert books_of(db, "Terry Pratchett") == ["Good Omens", "Mort"]
    assert books_of(db, "Neil Gaiman") == ["Good Omens"]


def test_an_author_is_joined_to_a_book_once(db: sqlite3.Connection) -> None:
    with pytest.raises(sqlite3.IntegrityError):
        db.execute("INSERT INTO book_authors VALUES (1, 1)")
```

## Quiz

1. On the side of the many: in `loans`.
2. One column can hold only one number. A table in between has one row for each pair, so there can be as many pairs as you like.
3. `JOIN` shows only rows with a partner. `LEFT JOIN` keeps all rows of the first table.
4. When the other rows are still needed. One `DELETE` can then remove much more than you expected.
5. No. "What the member paid on that day" is a fact of its own. It must not change when the price changes.
