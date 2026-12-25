"""The migrations must build exactly the tables that the models describe."""

from alembic.autogenerate import compare_metadata
from alembic.migration import MigrationContext
from sqlalchemy import CheckConstraint, Engine, inspect

from app.database import Base
from app.migrate import downgrade, upgrade


def test_migrations_and_models_agree(engine: Engine) -> None:
    upgrade(engine)
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        assert compare_metadata(context, Base.metadata) == []


def test_the_check_rules_agree_too(engine: Engine) -> None:
    # compare_metadata does not look at CHECK rules, so we compare their names.
    upgrade(engine)
    for table in Base.metadata.sorted_tables:
        in_models = {
            rule.name for rule in table.constraints if isinstance(rule, CheckConstraint)
        }
        in_database = inspect(engine).get_check_constraints(table.name)
        assert {rule["name"] for rule in in_database} == in_models


def test_there_is_a_way_back(engine: Engine) -> None:
    upgrade(engine)
    downgrade(engine, "base")
    assert inspect(engine).get_table_names() == ["alembic_version"]
    upgrade(engine)


def test_every_foreign_key_has_an_index(engine: Engine) -> None:
    upgrade(engine)
    look = inspect(engine)
    for table in Base.metadata.sorted_tables:
        first_columns = {
            index["column_names"][0] for index in look.get_indexes(table.name)
        }
        first_columns |= {
            rule["column_names"][0] for rule in look.get_unique_constraints(table.name)
        }
        first_columns.add(look.get_pk_constraint(table.name)["constrained_columns"][0])
        for link in look.get_foreign_keys(table.name):
            assert link["constrained_columns"][0] in first_columns
