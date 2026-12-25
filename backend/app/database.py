"""The one engine of the app, and a session for each request."""

import asyncio
from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy import URL, Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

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


def pool_options(url: URL, pool_size: int) -> dict[str, Any]:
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


def make_engine(url: str | URL, **options: Any) -> Engine:  # noqa: ANN401
    # Error texts must not show the values. They may be private.
    engine = create_engine(url, hide_parameters=True, **options)
    if engine.dialect.name == "sqlite":

        @event.listens_for(engine, "connect")
        def check_references(connection, record) -> None:  # noqa: ANN001
            # SQLite checks foreign keys only if each connection asks for it.
            connection.execute("PRAGMA foreign_keys = ON")

    return engine


def open_database() -> Iterator[sessionmaker[Session]]:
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


def open_places() -> Iterator[asyncio.Semaphore]:
    yield asyncio.Semaphore(MOST_INSIDE)


Places = Annotated[asyncio.Semaphore, Depends(open_places, scope="lifespan")]


async def get_place(places: Places) -> AsyncIterator[None]:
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
) -> Iterator[Session]:
    """Give each request its own session. What is not committed is taken back."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]
