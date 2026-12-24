"""Books, and librarians who are on duty."""

from sqlalchemy import Engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    copies: Mapped[int]


class Librarian(Base):
    __tablename__ = "librarians"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    on_duty: Mapped[bool]


def fill(engine: Engine) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Book(title="Emma", copies=2), Book(title="Dune", copies=3)])
        session.add(Librarian(name="Asha", on_duty=True))
        session.add(Librarian(name="Ravi", on_duty=True))
        session.commit()


def open_session(engine: Engine, level: str) -> Session:
    """Open a Session whose transactions all have this isolation level."""
    return Session(engine.execution_options(isolation_level=level))
