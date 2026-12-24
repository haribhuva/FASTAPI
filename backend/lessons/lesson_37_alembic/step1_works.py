"""Step 1: run the real migrations of the app, on an empty practice database."""

from sqlalchemy import Engine, inspect, text

from app.migrate import downgrade, upgrade
from app.practice_database import practice_database


def tables(engine: Engine) -> list[str]:
    return sorted(inspect(engine).get_table_names())


def revision(engine: Engine) -> str | None:
    with engine.connect() as connection:
        return connection.scalar(text("SELECT version_num FROM alembic_version"))


if __name__ == "__main__":
    with practice_database() as engine:
        print("at the start:", tables(engine))
        upgrade(engine, "0001")
        print("after 0001:  ", tables(engine))
        print("revision:    ", revision(engine))
        downgrade(engine, "base")
        print("all the way back:", tables(engine), revision(engine))
