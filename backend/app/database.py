"""The one engine of the app, and a session for each request."""

from collections.abc import Iterator
from typing import Annotated, Any

from fastapi import Depends
from sqlalchemy import URL, Engine, MetaData, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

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


def get_session(new_session: NewSession) -> Iterator[Session]:
    """Give each request its own session. What is not committed is taken back."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]
