"""The one engine of the app, and a session for each request."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.settings import get_settings


class Base(DeclarativeBase):
    """All tables of the library belong to this class."""


def make_engine(url: str) -> Engine:
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def check_references(connection, record) -> None:  # noqa: ANN001
            # SQLite checks foreign keys only if each connection asks for it.
            connection.execute("PRAGMA foreign_keys = ON")

    return engine


def open_database() -> Iterator[sessionmaker[Session]]:
    """Open the database when the app starts, and close it when the app stops."""
    engine = make_engine(get_settings().database_url)
    Base.metadata.create_all(engine)
    # The answer is built after the commit, so the objects must stay readable.
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


NewSession = Annotated[sessionmaker[Session], Depends(open_database, scope="lifespan")]


def get_session(new_session: NewSession) -> Iterator[Session]:
    """Give each request its own session. What is not committed is taken back."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]
