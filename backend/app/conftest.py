"""Fixtures for all tests of the app. pytest reads this file by itself."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlalchemy import Engine
from sqlalchemy.orm import Session, sessionmaker

from app import passwords
from app.add_examples import add_examples
from app.ask import load_ai
from app.cache import Cache, open_cache
from app.database import Base, make_engine, open_database
from app.fake_llm import FakeModel
from app.jobs import work_once
from app.llm import CarefulModel, get_model
from app.login import get_current_member, guard
from app.main import app, buckets
from app.meaning import FakeEmbedder, get_embedder
from app.members import joins
from app.models import Member
from app.practice_database import practice_database
from app.security_log import security_log

# Count only in the memory. The tests must not fill the buckets of the real app.
for each in (buckets, guard.pairs, guard.addresses, joins):
    each.shared = Cache(None)

# Not in the database, so that the first member of a test still gets the number 1.
LIBRARIAN = Member(id=1_000, name="Libby", email="libby@example.com", is_librarian=True)


@pytest.fixture(autouse=True)
def quick_hashes(monkeypatch: pytest.MonkeyPatch) -> None:
    """Real hashes are slow on purpose. The tests need many of them."""
    quick = PasswordHash((Argon2Hasher(time_cost=1, memory_cost=8, parallelism=1),))
    monkeypatch.setattr(passwords, "hasher", quick)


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
def visitor(new_session: sessionmaker[Session]) -> Iterator[TestClient]:
    """Start the app with the test's own database, and never with the real one."""
    app.dependency_overrides[open_database] = lambda: new_session
    # Without a cache. test_cache.py gives the app a real one.
    app.dependency_overrides[open_cache] = lambda: Cache(None)
    # Never the real ones, whatever the settings say. A test must not cost money.
    use_model(FakeModel())
    app.dependency_overrides[get_embedder] = FakeEmbedder
    app.dependency_overrides[load_ai] = lambda: None
    buckets.forget()
    guard.forget()
    joins.forget()
    security_log.forget()
    # https, because the login cookie travels only over HTTPS.
    with TestClient(app, base_url="https://localhost") as test_client:
        yield test_client
    app.dependency_overrides.clear()


def use_model(model: FakeModel) -> CarefulModel:
    """From now on, this model answers."""
    careful = CarefulModel(model)
    app.dependency_overrides[get_model] = lambda: careful
    return careful


def do_all_jobs(new_session: sessionmaker[Session]) -> None:
    """What the worker would do."""
    while work_once(new_session):
        pass


def act_as(member: Member) -> None:
    """From now on, this member is logged in. The real login has its own tests."""
    app.dependency_overrides[get_current_member] = lambda: member


@pytest.fixture
def client(visitor: TestClient) -> TestClient:
    """The same app, but a librarian is asking."""
    act_as(LIBRARIAN)
    return visitor
