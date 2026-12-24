"""Three linked tables. How deleting works is chosen by the caller."""

from pathlib import Path

from sqlalchemy import Engine, ForeignKey, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]

    # Reviews belong to the book, and go with it.
    reviews: Mapped[list[Review]] = relationship(
        back_populates="book", cascade="all, delete-orphan", passive_deletes=True
    )
    # Loans do not belong to the book. The database refuses to orphan them.
    loans: Mapped[list[Loan]] = relationship(
        back_populates="book", passive_deletes="all"
    )


class Review(Base):
    __tablename__ = "reviews"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id", ondelete="CASCADE"))
    stars: Mapped[int]

    book: Mapped[Book] = relationship(back_populates="reviews")


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member: Mapped[str]

    book: Mapped[Book] = relationship(back_populates="loans")


def make_engine(file: Path, base: type[DeclarativeBase] = Base) -> Engine:
    engine = create_engine(f"sqlite:///{file}")

    @event.listens_for(engine, "connect")
    def check_references(connection, record) -> None:  # noqa: ANN001
        connection.execute("PRAGMA foreign_keys = ON")

    base.metadata.create_all(engine)
    return engine
