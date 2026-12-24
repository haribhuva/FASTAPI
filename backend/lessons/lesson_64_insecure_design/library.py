"""Members, books with copies, and loans."""

from sqlalchemy import CheckConstraint, Engine, ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Member(Base):
    __tablename__ = "members"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("copies >= 0", name="never_below_zero"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    copies: Mapped[int]


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member_id: Mapped[int] = mapped_column(ForeignKey("members.id"))


class RefusedError(Exception):
    pass


def fill(engine: Engine) -> Engine:
    """The exam is on Monday. There are 40 copies of the one important book."""
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Member(name="Eve"), Member(name="Asha")])
        session.add(Book(title="Statistics for the Exam", copies=40))
        session.add_all(Book(title=f"Novel {n}", copies=1) for n in range(1, 11))
        session.commit()
    return engine


def in_memory() -> Engine:
    return fill(create_engine("sqlite://", poolclass=StaticPool))
