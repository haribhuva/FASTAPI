"""Fixtures for all tests of the app. pytest reads this file by itself."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.add_examples import add_examples
from app.database import Base, make_engine, open_database
from app.main import app


@pytest.fixture
def new_session(tmp_path: Path) -> Iterator[sessionmaker[Session]]:
    """Make a database with three books, only for one test."""
    engine = make_engine(f"sqlite:///{tmp_path}/library.db")
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as session:
        add_examples(session)
    yield factory
    engine.dispose()


@pytest.fixture
def client(new_session: sessionmaker[Session]) -> Iterator[TestClient]:
    """Start the app with the test's own database, and never with the real one."""
    app.dependency_overrides[open_database] = lambda: new_session
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
