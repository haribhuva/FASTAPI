"""These tests check the claims of lesson 31."""

import logging
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from lessons.lesson_31_db_fastapi import step1_works, step3_better
from lessons.lesson_31_db_fastapi.models import Base
from lessons.lesson_31_db_fastapi.step1_works import open_database
from lessons.lesson_31_db_fastapi.step2_breaks import (
    add_many_at_once,
    add_twice,
    make_app,
)


@pytest.fixture(params=[step1_works.app, step3_better.app], ids=["step1", "step3"])
def client(request: pytest.FixtureRequest, tmp_path: Path) -> Iterator[TestClient]:
    app: FastAPI = request.param
    engine = create_engine(f"sqlite:///{tmp_path}/library.db")
    Base.metadata.create_all(engine)
    new_session = sessionmaker(engine, expire_on_commit=False)
    app.dependency_overrides[open_database] = lambda: new_session
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    engine.dispose()


def test_a_book_can_be_added_and_found(client: TestClient) -> None:
    added = client.post("/books", json={"title": "Emma", "copies": 2})
    assert added.status_code == 201
    assert added.json() == {"id": 1, "title": "Emma", "copies": 2}
    assert client.get("/books/1").json() == added.json()
    assert client.get("/books").json() == [added.json()]
    assert client.get("/books/2").status_code == 404


def test_the_same_title_twice(client: TestClient) -> None:
    client.post("/books", json={"title": "Emma"})
    second = client.post("/books", json={"title": "Emma"}).status_code
    assert second == (409 if client.app is step3_better.app else 500)
    assert client.post("/books", json={"title": "Dune"}).status_code == 201


def test_a_giant_number(client: TestClient) -> None:
    answer = client.get("/books/99999999999999999999").status_code
    assert answer == (422 if client.app is step3_better.app else 500)


def test_the_broken_app_breaks(tmp_path: Path) -> None:
    logging.disable(logging.CRITICAL)
    try:
        app = make_app(tmp_path / "library.db")
        with TestClient(app, raise_server_exceptions=False) as broken:
            assert add_twice(broken) == [201, 201]
            assert broken.get("/titles").json() == ["Emma"]
            assert add_many_at_once(broken, 60)[500] > 0
    finally:
        logging.disable(logging.NOTSET)


def test_a_giant_number_in_the_body(client: TestClient) -> None:
    book = {"title": "Emma", "copies": 99999999999999999999}
    assert client.post("/books", json=book).status_code == 422
