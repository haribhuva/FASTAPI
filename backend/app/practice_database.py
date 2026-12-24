"""Empty PostgreSQL databases for lessons and tests. They never touch your books."""

import os
from collections.abc import Iterator
from contextlib import contextmanager

from sqlalchemy import URL, Engine, create_engine, text
from sqlalchemy.exc import OperationalError

from app.settings import get_settings

# The number of this process, so that two programs never share one database.
PRACTICE = f"library_practice_{os.getpid()}"


class NoPostgresError(Exception):
    """PostgreSQL is needed, but it does not answer."""


def server_url() -> URL:
    """Give back the address in the settings, if it leads to PostgreSQL."""
    url = get_settings().database_address()
    if url.get_backend_name() != "postgresql":
        raise NoPostgresError("LIBRARY_DATABASE_URL is not PostgreSQL. See lesson 36.")
    return url


@contextmanager
def practice_database(**options: object) -> Iterator[Engine]:
    """Make an empty database, lend its engine, and delete the database at the end.

    The options go to create_engine.
    """
    url = server_url()
    # CREATE DATABASE is not allowed inside a transaction, hence AUTOCOMMIT.
    office = create_engine(
        url,
        isolation_level="AUTOCOMMIT",
        connect_args={"connect_timeout": 3},
    )
    remove = text(f"DROP DATABASE IF EXISTS {PRACTICE} WITH (FORCE)")
    try:
        with office.connect() as connection:
            connection.execute(remove)
            connection.execute(text(f"CREATE DATABASE {PRACTICE}"))
    except OperationalError as error:
        office.dispose()
        raise NoPostgresError(f"PostgreSQL does not answer: {error.orig}") from error
    engine = create_engine(url.set(database=PRACTICE), **options)
    try:
        yield engine
    finally:
        engine.dispose()
        with office.connect() as connection:
            connection.execute(remove)
        office.dispose()
