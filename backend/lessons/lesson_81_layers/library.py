"""Books and loans in a small SQLite database, and the errors of the library."""

from sqlalchemy import Engine, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    copies: Mapped[int]


class Loan(Base):
    __tablename__ = "loans"
    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member_id: Mapped[int]


class CannotLendError(Exception):
    """The rules of the library say no. The text says why."""


MOST_LOANS = 2


def make_library() -> Engine:
    # One connection for all threads, because this database lives only in memory.
    engine = create_engine(
        "sqlite://",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Book(id=1, title="Dune", copies=1),
                Book(id=2, title="Emma", copies=5),
                Book(id=3, title="Kim", copies=5),
            ]
        )
        session.commit()
    return engine
