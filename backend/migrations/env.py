"""Alembic runs this file for each command. It says which database and which models."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from app import models  # noqa: F401 - without this import, Base knows no tables
from app.database import Base, make_engine
from app.settings import get_settings


def run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


lent = context.config.attributes.get("connection")
if lent is not None:
    # A test lends us its own connection.
    run(lent)
else:
    fileConfig(context.config.config_file_name, disable_existing_loggers=False)
    engine = make_engine(get_settings().database_address())
    with engine.connect() as connection:
        run(connection)
    engine.dispose()
