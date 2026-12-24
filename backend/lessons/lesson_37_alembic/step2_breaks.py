"""Step 2: DO NOT USE IN PRODUCTION. Three ways to change a table badly."""

import sqlalchemy as sa
from sqlalchemy import Engine, MetaData
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.practice_database import practice_database
from lessons.lesson_37_alembic.library import (
    columns,
    differences,
    make_old_table,
    migration,
    rows,
)


class Base(DeclarativeBase):
    metadata = MetaData()


class Book(Base):
    """The model of today: "name" is called "title" now."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str]


def rename_as_alembic_suggests(engine: Engine, may_be_empty: bool = False) -> None:
    with migration(engine) as op:
        # The mistake: a new empty column, and the old one is thrown away.
        op.add_column("books", sa.Column("title", sa.String(), nullable=may_be_empty))
        op.drop_column("books", "name")


def add_language_badly(engine: Engine) -> None:
    with migration(engine) as op:
        # The mistake: which language do the old books get?
        op.add_column("books", sa.Column("language", sa.String(), nullable=False))


if __name__ == "__main__":
    with practice_database() as engine:
        make_old_table(engine)
        Base.metadata.create_all(engine)
        print("1. create_all:", columns(engine))

        try:
            add_language_badly(engine)
        except IntegrityError as error:
            print("2. new column:", str(error.orig).splitlines()[0])

        print("3. Alembic suggests:", differences(engine, Base.metadata))
        try:
            rename_as_alembic_suggests(engine)
        except IntegrityError as error:
            print("   as suggested:", str(error.orig).splitlines()[0])
        rename_as_alembic_suggests(engine, may_be_empty=True)
        print("   after a 'repair':", rows(engine))
