"""Helpers of this lesson. The tables are those of lesson 28."""

from pathlib import Path

from sqlalchemy import Engine, event, inspect
from sqlalchemy.orm import Session

from lessons.lesson_28_core_orm.models import Base, Book, make_engine

STATES = ("transient", "pending", "persistent", "deleted", "detached")


def open_library(folder: str | Path) -> Engine:
    engine = make_engine(Path(folder) / "library.db")
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        session.add(Book(title="Dune", author="Frank Herbert"))
        session.commit()
        session.add(Book(title="Emma", author="Jane Austen", copies=2))
        session.commit()
    return engine


def state(thing: object) -> str:
    """Say in which of the five states an object is."""
    facts = inspect(thing)
    return next(name for name in STATES if getattr(facts, name))


def listen(engine: Engine) -> list[str]:
    """Return a list to which every later SQL command is added."""
    commands = []

    @event.listens_for(engine, "before_cursor_execute")
    def write_down(connection, cursor, command, *rest) -> None:  # noqa: ANN001, ANN002
        commands.append(command.replace("\n", ""))

    return commands
