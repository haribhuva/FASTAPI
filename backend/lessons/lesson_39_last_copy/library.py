"""Books, loans, and a way to let many members come at the same moment."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from sqlalchemy import CheckConstraint, Engine, ForeignKey, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

Lend = Callable[[Session, int, int], bool]


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"
    __table_args__ = (CheckConstraint("copies >= 0"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    copies: Mapped[int]


class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    member_id: Mapped[int]


def fill(engine: Engine, copies: int = 1) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Book(title="Dune", copies=copies))
        session.commit()


def all_at_once(engine: Engine, lend: Lend, members: int) -> int:
    """All members want book 1 at the same moment. Return how many heard "yes"."""
    start = Barrier(members, timeout=30)  # if one visitor fails, nobody waits for ever

    def visit(member_id: int) -> bool:
        with Session(engine) as session:
            session.get(Book, 1)  # look at the book first, as a real request does
            session.commit()
            start.wait()
            return lend(session, 1, member_id)

    with ThreadPoolExecutor(members) as pool:
        return sum(pool.map(visit, range(1, members + 1)))


def count(engine: Engine) -> tuple[int, int]:
    """Return the copies on the shelf, and the loans."""
    with Session(engine) as session:
        loans = session.scalar(select(func.count()).select_from(Loan))
        return session.get_one(Book, 1).copies, loans
