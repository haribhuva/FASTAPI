"""Alembic runs this file for each command. It says which database and which models."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection, text

from app import models  # noqa: F401 - without this import, Base knows no tables
from app.database import Base, make_engine
from app.settings import get_settings


def run(connection: Connection) -> None:
    context.configure(
        connection=connection,
        target_metadata=Base.metadata,
        # Each step ends with its own commit, so no lock lasts for all of them.
        transaction_per_migration=True,
    )
    with context.begin_transaction():
        context.run_migrations()


lent = context.config.attributes.get("connection")
if lent is not None:
    # A test lends us its own connection.
    run(lent)
else:
    if context.config.config_file_name is not None:
        fileConfig(context.config.config_file_name, disable_existing_loggers=False)
    engine = make_engine(get_settings().database_address())
    with engine.connect() as connection:
        if engine.dialect.name == "postgresql":
            # Do not let a waiting migration block all visitors (lesson 43).
            connection.execute(text("SET lock_timeout = '3s'"))
            connection.commit()
        run(connection)
    engine.dispose()
