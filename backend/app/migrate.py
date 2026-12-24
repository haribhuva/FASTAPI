"""Run the migrations from Python. Tests and lessons use this."""

from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import Engine

BACKEND = Path(__file__).parent.parent


def upgrade(engine: Engine, to: str = "head") -> None:
    """Bring this database up to a revision, usually the newest one."""
    config = Config(BACKEND / "alembic.ini")
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.upgrade(config, to)


def downgrade(engine: Engine, to: str) -> None:
    """Take this database back to an earlier revision."""
    config = Config(BACKEND / "alembic.ini")
    with engine.begin() as connection:
        config.attributes["connection"] = connection
        command.downgrade(config, to)
