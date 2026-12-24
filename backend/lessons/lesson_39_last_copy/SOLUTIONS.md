# Lesson 39: Solutions

## Easy

1. In one step: `views = views + 1`.
2. Check at the end. Nobody can hold a lock for ten minutes.
3. Lock first. Python has to decide something between reading and writing, and it is quick.

## Medium

`my_many.py`:

```python
from sqlalchemy import update
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import Book, Loan


def lend_many(session: Session, book_id: int, member_id: int, how_many: int) -> bool:
    take = (
        update(Book)
        .where(Book.id == book_id, Book.copies >= how_many)
        .values(copies=Book.copies - how_many)
    )
    if session.execute(take).rowcount == 0:
        return False
    for _ in range(how_many):
        session.add(Loan(book_id=book_id, member_id=member_id))
    session.commit()
    return True
```

`test_my_many.py`:

```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_39_last_copy.library import all_at_once, count, fill
from lessons.lesson_39_last_copy.my_many import lend_many


def two(session: Session, book_id: int, member_id: int) -> bool:
    return lend_many(session, book_id, member_id, 2)


def test_two_schools_get_their_books(postgres: Engine) -> None:
    fill(postgres, copies=5)
    assert all_at_once(postgres, two, members=3) == 2
    assert count(postgres) == (1, 4)
```

Two schools hear "yes". One copy stays, and there are four loans. The condition is `>= how_many`, not `> 0`. With `> 0`, the third school would try to take 2 from 1. Then the rule `CHECK (copies >= 0)` would raise an error.

## Hard

`my_version.py`:

```python
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Page(Base):
    __tablename__ = "pages"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    version: Mapped[int] = mapped_column()

    __mapper_args__ = {"version_id_col": version}
```

`test_my_version.py`:

```python
import pytest
from sqlalchemy import Engine
from sqlalchemy.orm import Session
from sqlalchemy.orm.exc import StaleDataError

from lessons.lesson_39_last_copy.my_version import Base, Page


def test_the_second_librarian_is_stopped(postgres: Engine) -> None:
    Base.metadata.create_all(postgres)
    with Session(postgres) as session:
        session.add(Page(title="Duen"))
        session.commit()
    with Session(postgres) as asha, Session(postgres) as ravi:
        first, second = asha.get_one(Page, 1), ravi.get_one(Page, 1)
        first.title = "Dune"
        second.title = "DUNE"
        asha.commit()
        with pytest.raises(StaleDataError):
            ravi.commit()
    with Session(postgres) as session:
        page = session.get_one(Page, 1)
        assert (page.title, page.version) == ("Dune", 2)
```

409 fits: "somebody has changed this in the meantime". Do not simply try again here. Ravi must see Asha's change first, and decide.

In a real API, the two librarians send **separate requests**, with separate Sessions. So the form must contain the version, and Ravi must send it back.

## Quiz

1. Everybody had read a 1, and wrote a 0. The 0 is allowed.
2. It works only inside one program. A second copy of the app does not know it.
3. No row fitted: there is no copy left, or no such book.
4. Yes. They can only not change it, or lock it themselves.
5. When many want to change the same row. Then most tries fail and are repeated.
