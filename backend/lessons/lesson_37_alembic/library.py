"""Small helpers: look at a table, compare it with a model, and change it."""

from collections.abc import Iterator
from contextlib import contextmanager

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import Engine, MetaData, inspect, text


def make_old_table(engine: Engine) -> None:
    """Books as they were last year, with 2 rows. The title is called "name"."""
    with engine.begin() as connection:
        connection.execute(
            text("CREATE TABLE books (id integer PRIMARY KEY, name varchar NOT NULL)")
        )
        connection.execute(text("INSERT INTO books VALUES (1, 'Emma'), (2, 'Dune')"))


def columns(engine: Engine) -> list[str]:
    return [column["name"] for column in inspect(engine).get_columns("books")]


def rows(engine: Engine) -> list[tuple]:
    with engine.connect() as connection:
        found = connection.execute(text("SELECT * FROM books ORDER BY id"))
        return [tuple(row) for row in found]


def differences(engine: Engine, metadata: MetaData) -> list[str]:
    """Ask Alembic what it would change, in short words."""
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        found = compare_metadata(context, metadata)
    return [f"{kind} {item.name}" for kind, *_, item in found]


@contextmanager
def migration(engine: Engine) -> Iterator[Operations]:
    """Lend the same "op" that a migration file has, inside one transaction."""
    with engine.begin() as connection:
        context = MigrationContext.configure(connection)
        yield Operations(context)
