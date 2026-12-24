"""Books, members, loans and reviews, many of them, and a list of sent commands."""

from pathlib import Path

from sqlalchemy import Engine, ForeignKey, create_engine, event, insert
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    reviews: Mapped[list[Review]] = relationship(back_populates="book")
    loans: Mapped[list[Loan]] = relationship(back_populates="book")


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    stars: Mapped[int]
    book: Mapped[Book] = relationship(back_populates="reviews")


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"), index=True)
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))
    book: Mapped[Book] = relationship(back_populates="loans")
    member: Mapped[Member] = relationship()


def open_library(folder: str | Path, number_of_books: int = 200) -> Engine:
    """Each book has 10 reviews and 10 loans, all by different members."""
    engine = create_engine(f"sqlite:///{Path(folder) / 'library.db'}")
    Base.metadata.create_all(engine)
    books = range(1, number_of_books + 1)
    pairs = [(book, n) for book in books for n in range(10)]
    members = range(1, len(pairs) + 1)
    with engine.begin() as connection:
        connection.execute(insert(Book), [{"title": f"Book {n}"} for n in books])
        connection.execute(insert(Member), [{"name": f"Member {n}"} for n in members])
        reviews = [{"book_id": book, "stars": n % 5 + 1} for book, n in pairs]
        connection.execute(insert(Review), reviews)
        # The members take turns, so that the newest loans have different books.
        loans = [
            {"book_id": m % number_of_books + 1, "member_id": m + 1}
            for m in range(len(pairs))
        ]
        connection.execute(insert(Loan), loans)
    return engine


def listen(engine: Engine) -> list[str]:
    """Return a list to which every later SQL command is added."""
    commands = []

    @event.listens_for(engine, "before_cursor_execute")
    def write_down(connection, cursor, command, *rest) -> None:  # noqa: ANN001, ANN002
        commands.append(" ".join(command.split()))

    return commands
