"""A fixture for the lessons that need PostgreSQL (from lesson 36 on)."""

from collections.abc import Iterator

import pytest
from sqlalchemy import Engine

from app.practice_database import NoPostgresError, practice_database


@pytest.fixture
def postgres() -> Iterator[Engine]:
    """Lend an empty database, or skip the test if PostgreSQL is not there."""
    try:
        with practice_database() as engine:
            yield engine
    except NoPostgresError as error:
        pytest.skip(str(error))
