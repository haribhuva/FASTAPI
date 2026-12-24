# Lesson 32: Solutions

## Easy

1. Go too. A line without its order means nothing.
2. Refuse. Bills must be kept, often even by law.
3. Stay without a parent. The books still exist.
4. Go too.

## Medium

`my_shelves.py`:

```python
from sqlalchemy import ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Shelf(Base):
    __tablename__ = "shelves"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]

    books: Mapped[list[Book]] = relationship(
        back_populates="shelf", passive_deletes=True
    )


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    shelf_id: Mapped[int | None] = mapped_column(
        ForeignKey("shelves.id", ondelete="SET NULL")
    )

    shelf: Mapped[Shelf | None] = relationship(back_populates="books")
```

`test_my_shelves.py`:

```python
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import make_engine
from lessons.lesson_32_cascades.my_shelves import Base, Book, Shelf


def test_the_books_stay(tmp_path: Path) -> None:
    engine = make_engine(tmp_path / "library.db", Base)
    with Session(engine) as session:
        session.add(Shelf(name="History", books=[Book(title="Emma")]))
        session.commit()
        session.delete(session.get_one(Shelf, 1))
        session.commit()
        book = session.get_one(Book, 1)
        assert book.title == "Emma"
        assert book.shelf is None
    engine.dispose()
```

## Hard

`my_removal.py`:

```python
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import Book


def remove_book(session: Session, book_id: int) -> list[str]:
    book = session.get_one(Book, book_id)
    names = [loan.member for loan in book.loans]
    if names:
        return names
    session.delete(book)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        # Somebody borrowed the book in this very moment. Now we can read who.
        return [loan.member for loan in session.get_one(Book, book_id).loans]
    return []
```

`test_my_removal.py`:

```python
from pathlib import Path

from sqlalchemy.orm import Session

from lessons.lesson_32_cascades.library import Book, Loan, make_engine
from lessons.lesson_32_cascades.my_removal import remove_book


def test_a_lent_book_names_its_readers(tmp_path: Path) -> None:
    engine = make_engine(tmp_path / "library.db")
    with Session(engine) as session:
        loans = [Loan(member="Asha"), Loan(member="Ravi")]
        session.add(Book(title="Emma", loans=loans))
        session.add(Book(title="Kim"))
        session.commit()
        assert remove_book(session, 1) == ["Asha", "Ravi"]
        assert session.get(Book, 1) is not None
        assert remove_book(session, 2) == []
        assert session.get(Book, 2) is None
    engine.dispose()
```

Between our reading and our commit, somebody can borrow the book. Then the foreign key refuses, and we must not answer "deleted". After the rollback, all objects are expired, so the second look reads fresh values.

## Quiz

1. A foreign key is a column in the table. A relationship is a link between Python objects, which uses that column.
2. It joins the two sides of one link. If you change one side in Python, the other one follows.
3. It sets their foreign key to `NULL`. If the column does not allow that, you get an error.
4. A child that was taken out of its parent's list. With `delete-orphan`, it is deleted.
5. The Session does not have to read the reviews and name them one by one. The database deletes them itself.
