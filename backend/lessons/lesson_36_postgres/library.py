"""One table, and three questions that go to SQLite and to PostgreSQL."""

from pathlib import Path

from sqlalchemy import Engine, String, create_engine, text
from sqlalchemy.exc import DBAPIError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(20))
    copies: Mapped[int]


def open_sqlite(folder: str | Path) -> Engine:
    # timeout: wait only one second for a busy file, not five.
    file = Path(folder) / "library.db"
    return create_engine(f"sqlite:///{file}", connect_args={"timeout": 1})


def fill(engine: Engine) -> None:
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all([Book(title="Emma", copies=2), Book(title="Dune", copies=1)])
        session.commit()


def attempt(engine: Engine, command: str) -> str:
    """Send one command, and tell in one line what came back."""
    try:
        with engine.begin() as connection:
            result = connection.execute(text(command))
            if result.returns_rows:
                return f"answer: {result.scalars().all()}"
            return "accepted"
    except DBAPIError as error:
        return "refused: " + str(error.orig).splitlines()[0]
