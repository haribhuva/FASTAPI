"""Step 3: read the suggestion, and say what you really mean."""

import sqlalchemy as sa
from sqlalchemy import Engine

from app.practice_database import practice_database
from lessons.lesson_37_alembic.library import (
    columns,
    differences,
    make_old_table,
    migration,
    rows,
)
from lessons.lesson_37_alembic.step2_breaks import Base


def rename_title(engine: Engine) -> None:
    with migration(engine) as op:
        op.alter_column("books", "name", new_column_name="title")


def add_language(engine: Engine) -> None:
    with migration(engine) as op:
        # server_default: the database fills the old rows itself.
        language = sa.Column(
            "language", sa.String(), nullable=False, server_default="unknown"
        )
        op.add_column("books", language)


def stop_halfway(engine: Engine) -> None:
    with migration(engine) as op:
        op.add_column("books", sa.Column("shelf", sa.String()))
        raise RuntimeError("the power is gone")


if __name__ == "__main__":
    with practice_database() as engine:
        make_old_table(engine)
        rename_title(engine)
        print("differences:", differences(engine, Base.metadata))
        print("the books now:", rows(engine))
        add_language(engine)
        print("with a language:", rows(engine))
        try:
            stop_halfway(engine)
        except RuntimeError as error:
            print(f"{error}:", columns(engine))
