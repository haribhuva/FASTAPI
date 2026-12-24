# Lesson 29: Solutions

## Easy

1. transient
2. pending
3. persistent
4. detached

```python
import tempfile

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import open_library, state

with tempfile.TemporaryDirectory() as folder:
    engine = open_library(folder)
    session = Session(engine)
    book = Book(title="Kim", author="Rudyard Kipling")
    print(state(book))
    session.add(book)
    print(state(book))
    session.commit()
    print(state(book))
    session.close()
    print(state(book))
    engine.dispose()
```

## Medium

- **A:** One command, sent with two sets of values, because both change the same column. Our list shows it once. With different columns, there would be two.
- **B:** None. The Session compares with the value that it read. In the end, nothing is different.
- **C:** One. `first` and `second` are the same object.

```python
import tempfile

from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import listen, open_library


def updates(commands: list[str]) -> int:
    return len([command for command in commands if command.startswith("UPDATE")])


with tempfile.TemporaryDirectory() as folder:
    engine = open_library(folder)
    commands = listen(engine)

    with Session(engine) as session:
        one, two = session.get(Book, 1), session.get(Book, 2)
        one.copies = 5
        two.copies = 6
        session.commit()
    print("A:", updates(commands))

    commands.clear()
    with Session(engine) as session:
        book = session.get(Book, 1)
        before = book.copies
        book.copies = 9
        book.copies = before
        session.commit()
    print("B:", updates(commands))

    commands.clear()
    with Session(engine) as session:
        first, second = session.get(Book, 1), session.get(Book, 1)
        first.copies = 8
        second.author = "F. Herbert"
        session.commit()
    print("C:", updates(commands))
    engine.dispose()
```

## Hard

```python
from pathlib import Path

from sqlalchemy import Engine, select
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Book
from lessons.lesson_29_identity.library import open_library

QUESTION = select(Book).where(Book.id == 2)


def take_all_copies(engine: Engine) -> None:
    with Session(engine) as other:
        other.get(Book, 2).copies = 0
        other.commit()


def test_the_old_value_stays(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        book = session.get(Book, 2)
        take_all_copies(engine)
        assert session.scalars(QUESTION).one() is book
        assert book.copies == 2
    engine.dispose()


def test_populate_existing_reads_again(tmp_path: Path) -> None:
    engine = open_library(tmp_path)
    with Session(engine) as session:
        book = session.get(Book, 2)
        take_all_copies(engine)
        again = QUESTION.execution_options(populate_existing=True)
        assert session.scalars(again).one() is book
        assert book.copies == 0
    engine.dispose()
```

Keep the book in a variable, here `book`. If nobody uses the object, it may leave the desk, and then the next question reads it fresh.

With a change of your own, you see your own value. The Session often sends it to the database before it asks a question. Lesson 30 explains that. Then the question reads your own value back. If that is switched off, your change is lost. So do not mix the two: read
again first, and then change.

## Quiz

1. In one Session, one row is always one object.
2. You may have changed the object. Your work would be overwritten.
3. Only the object in memory changes. There is no error, and nothing is saved.
4. It asks if the book is not on the desk, or if there was a commit or a rollback since it was read.
5. A detached object may be old, and nobody watches its changes. With the number, the other job reads the newest values itself.
