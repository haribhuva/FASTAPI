"""These tests check the claims of lesson 37."""

import pytest
from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError

from app.migrate import downgrade, upgrade
from lessons.lesson_37_alembic.library import (
    columns,
    differences,
    make_old_table,
    rows,
)
from lessons.lesson_37_alembic.step1_works import revision, tables
from lessons.lesson_37_alembic.step2_breaks import (
    Base,
    add_language_badly,
    rename_as_alembic_suggests,
)
from lessons.lesson_37_alembic.step3_better import (
    add_language,
    rename_title,
    stop_halfway,
)


def test_forward_and_back(postgres: Engine) -> None:
    upgrade(postgres, "0001")
    assert revision(postgres) == "0001"
    assert "books" in tables(postgres)
    downgrade(postgres, "base")
    assert (tables(postgres), revision(postgres)) == (["alembic_version"], None)


def test_create_all_does_not_change_an_old_table(postgres: Engine) -> None:
    make_old_table(postgres)
    Base.metadata.create_all(postgres)
    assert columns(postgres) == ["id", "name"]


def test_the_suggested_rename_loses_the_titles(postgres: Engine) -> None:
    make_old_table(postgres)
    found = differences(postgres, Base.metadata)
    assert found == ["add_column title", "remove_column name"]
    with pytest.raises(IntegrityError, match="contains null values"):
        rename_as_alembic_suggests(postgres)
    assert rows(postgres) == [(1, "Emma"), (2, "Dune")]
    rename_as_alembic_suggests(postgres, may_be_empty=True)
    assert rows(postgres) == [(1, None), (2, None)]


def test_a_real_rename_keeps_the_titles(postgres: Engine) -> None:
    make_old_table(postgres)
    rename_title(postgres)
    assert differences(postgres, Base.metadata) == []
    assert rows(postgres) == [(1, "Emma"), (2, "Dune")]


def test_a_required_column_needs_a_value_for_old_rows(postgres: Engine) -> None:
    make_old_table(postgres)
    with pytest.raises(IntegrityError, match="contains null values"):
        add_language_badly(postgres)
    add_language(postgres)
    assert rows(postgres)[0] == (1, "Emma", "unknown")


def test_a_migration_happens_completely_or_not_at_all(postgres: Engine) -> None:
    make_old_table(postgres)
    with pytest.raises(RuntimeError):
        stop_halfway(postgres)
    assert columns(postgres) == ["id", "name"]
