"""Books that everybody may see, and a door code that nobody may see."""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool


class Base(DeclarativeBase):
    pass


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]
    pages: Mapped[int]


class Librarian(Base):
    __tablename__ = "librarians"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    door_code: Mapped[str]


def filled() -> Engine:
    engine = create_engine(
        "sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add_all(
            [
                Book(title="Dune", pages=412),
                Book(title="Emma", pages=474),
                Book(title="Persuasion", pages=249),
                Librarian(name="Libby", door_code="4711"),
            ]
        )
        session.commit()
    return engine
