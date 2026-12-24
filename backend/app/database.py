"""The one engine of the app, and a session for each request."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import URL, Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.settings import get_settings

# Every rule gets a name that we know. A migration can only change what it can name.
NAMES = {
    "pk": "pk_%(table_name)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s",
    "ix": "ix_%(table_name)s_%(column_0_name)s",
}


class Base(DeclarativeBase):
    """All tables of the library belong to this class."""

    metadata = MetaData(naming_convention=NAMES)


def make_engine(url: str | URL) -> Engine:
    engine = create_engine(url)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def check_references(connection, record) -> None:  # noqa: ANN001
            # SQLite checks foreign keys only if each connection asks for it.
            connection.execute("PRAGMA foreign_keys = ON")

    return engine


def open_database() -> Iterator[sessionmaker[Session]]:
    """Open the database when the app starts, and close it when the app stops."""
    engine = make_engine(get_settings().database_address())
    # The answer is built after the commit, so the objects must stay readable.
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


NewSession = Annotated[sessionmaker[Session], Depends(open_database, scope="lifespan")]


def get_session(new_session: NewSession) -> Iterator[Session]:
    """Give each request its own session. What is not committed is taken back."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]
