"""The one engine of the app, and a session for each request."""

import asyncio
from collections.abc import AsyncGenerator, Generator
from typing import Annotated, Any, cast

from fastapi import Depends
from sqlalchemy import (
    URL,
    CursorResult,
    Delete,
    Engine,
    MetaData,
    Update,
    create_engine,
    event,
)
from sqlalchemy.engine.interfaces import DBAPIConnection
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import ConnectionPoolEntry

from app.errors import LibraryBusyError
from app.settings import get_settings
from app.slow_questions import report_slow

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


# No question runs for ever, and nobody blocks the others for ever (lesson 46).
LIMITS = {
    "statement_timeout": "10s",
    "lock_timeout": "5s",
    "idle_in_transaction_session_timeout": "30s",
}


def pool_options(url: URL, pool_size: int) -> dict[str, object]:
    """Options for the engine of the app. A SQLite file does not need them."""
    if url.get_backend_name() != "postgresql":
        return {}
    options = " ".join(f"-c {name}={value}" for name, value in LIMITS.items())
    return {
        "pool_size": pool_size,
        "max_overflow": 0,
        "pool_timeout": 5,
        "pool_pre_ping": True,
        "connect_args": {"options": options, "connect_timeout": 5},
    }


def make_engine(url: str | URL, **options: object) -> Engine:
    # Error texts must not show the values. They may be private.
    engine = create_engine(url, hide_parameters=True, **options)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def check_references(
            connection: DBAPIConnection, record: ConnectionPoolEntry
        ) -> None:
            # SQLite checks foreign keys only if each connection asks for it.
            cursor = connection.cursor()
            cursor.execute("PRAGMA foreign_keys = ON")
            cursor.close()

    return engine


def open_database() -> Generator[sessionmaker[Session]]:
    """Open the database when the app starts, and close it when the app stops."""
    settings = get_settings()
    url = settings.database_address()
    engine = make_engine(url, **pool_options(url, settings.database_pool_size))
    report_slow(engine)
    # The answer is built after the commit, so the objects must stay readable.
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


NewSession = Annotated[sessionmaker[Session], Depends(open_database, scope="lifespan")]


# So many visitors may be busy with the database at once. There must be fewer than the
# 40 threads of FastAPI. Otherwise all threads can wait for a connection, and those who
# have one find no thread to go on. Then everything stands still (lesson 100).
MOST_INSIDE = 30
PATIENCE = 2.0  # seconds at the door. After that, an honest "try again" is better


def open_places() -> Generator[asyncio.Semaphore]:
    yield asyncio.Semaphore(MOST_INSIDE)


Places = Annotated[asyncio.Semaphore, Depends(open_places, scope="lifespan")]


async def get_place(places: Places) -> AsyncGenerator[None]:
    """Wait at the door for a place. This is async, so waiting needs no thread."""
    try:
        async with asyncio.timeout(PATIENCE):
            await places.acquire()
    except TimeoutError:
        raise LibraryBusyError from None
    try:
        yield
    finally:
        places.release()


def get_session(
    new_session: NewSession, place: Annotated[None, Depends(get_place)]
) -> Generator[Session]:
    """Give each request its own session. What is not committed is taken back."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]


def rows_changed(db: Session, command: Update | Delete) -> int:
    """Run an UPDATE or a DELETE, and say how many rows it has changed."""
    # SQLAlchemy promises only a Result, but for these two it is always this kind.
    return cast(CursorResult[Any], db.execute(command)).rowcount
