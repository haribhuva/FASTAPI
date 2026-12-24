"""Tests for the database itself: files, rules and the real way to open it."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, make_url, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.add_examples import add_examples
from app.database import make_engine, open_database, pool_options
from app.main import app
from app.migrate import upgrade
from app.models import Book
from app.settings import get_settings


def test_members_are_still_there_after_a_restart(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setenv("LIBRARY_DATABASE_URL", f"sqlite:///{tmp_path}/real.db")
    get_settings.cache_clear()
    engine = make_engine(get_settings().database_address())
    upgrade(engine)
    engine.dispose()
    try:
        asha = {"email": "asha@example.com", "password": "a quiet reading room"}
        with TestClient(app, base_url="https://localhost") as first:
            joined = first.post("/members", json=asha | {"name": "Asha"})
            assert joined.status_code == 201
        with TestClient(app, base_url="https://localhost") as second:
            assert second.post("/login", json=asha).json()["name"] == "Asha"
    finally:
        get_settings.cache_clear()


def test_examples_are_added_only_once(new_session: sessionmaker[Session]) -> None:
    with new_session() as session:
        assert add_examples(session) == 0


@pytest.mark.parametrize("facts", [{"pages": 0}, {"copies": -1}, {"title": None}])
def test_the_table_refuses_bad_books(
    new_session: sessionmaker[Session], facts: dict[str, object]
) -> None:
    good = {"title": "Kim", "author": "Rudyard Kipling", "pages": 368, "copies": 1}
    with new_session() as session, pytest.raises(IntegrityError):
        session.add(Book(**(good | facts)))
        session.commit()


def test_postgres_gets_limits_and_sqlite_does_not() -> None:
    postgres = make_url("postgresql+psycopg://library@127.0.0.1:5433/library")
    options = pool_options(postgres, pool_size=3)
    assert (options["pool_size"], options["max_overflow"]) == (3, 0)
    assert "statement_timeout=10s" in options["connect_args"]["options"]
    assert pool_options(make_url("sqlite:///library.db"), pool_size=3) == {}


def test_the_real_app_uses_the_limits(
    engine: Engine, monkeypatch: pytest.MonkeyPatch
) -> None:
    if engine.dialect.name != "postgresql":
        pytest.skip("only PostgreSQL has these limits")
    address = engine.url.set(password=None).render_as_string()
    monkeypatch.setenv("LIBRARY_DATABASE_URL", address)
    monkeypatch.setenv("LIBRARY_DATABASE_PASSWORD", engine.url.password or "")
    get_settings.cache_clear()
    opened = open_database()
    try:
        with next(opened)() as session:
            assert session.scalar(text("SHOW statement_timeout")) == "10s"
            assert session.scalar(text("SHOW lock_timeout")) == "5s"
    finally:
        opened.close()
        get_settings.cache_clear()
