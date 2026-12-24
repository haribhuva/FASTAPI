"""Fixtures for all tests of the app. pytest reads this file by itself."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.add_examples import add_examples
from app.database import Base, make_engine, open_database
from app.main import app, buckets
from app.practice_database import practice_database


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    """Open an empty database: a small file, or PostgreSQL if TEST_ON asks for it."""
    if os.environ.get("TEST_ON") == "postgres":
        with practice_database() as engine:
            yield engine
    else:
        engine = make_engine(f"sqlite:///{tmp_path}/library.db")
        yield engine
        engine.dispose()


@pytest.fixture
def new_session(engine: Engine) -> sessionmaker[Session]:
    """Make the tables and three books, only for one test."""
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as session:
        add_examples(session)
    return factory


@pytest.fixture
def client(new_session: sessionmaker[Session]) -> Iterator[TestClient]:
    """Start the app with the test's own database, and never with the real one."""
    app.dependency_overrides[open_database] = lambda: new_session
    buckets.forget()
    with TestClient(app, base_url="http://localhost") as test_client:
        yield test_client
    app.dependency_overrides.clear()
