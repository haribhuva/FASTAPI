"""Tests for a bad day. TRY=step1_works runs them against the weak version."""

import importlib
import os

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_68_fail_safely.step1_works import account

step = os.environ.get("TRY", "step3_better")
module = importlib.import_module(f"lessons.lesson_68_fail_safely.{step}")


@pytest.fixture
def app() -> FastAPI:
    return module.make_app()


@pytest.fixture
def client(app: FastAPI) -> TestClient:
    return TestClient(app, raise_server_exceptions=False)


def test_a_good_day(app: FastAPI, client: TestClient) -> None:
    assert client.get("/archive?name=libby").status_code == 200
    assert client.get("/archive?name=eve").status_code == 403
    assert client.post("/pay").json() == "paid"
    assert account(app) == (6, 0)


def test_the_door_stays_closed_if_nobody_can_check(
    app: FastAPI, client: TestClient
) -> None:
    app.state.door.works = False
    for name in ("eve", "libby"):
        assert client.get("/archive", params={"name": name}).status_code == 503


def test_nobody_pays_twice(app: FastAPI, client: TestClient) -> None:
    app.state.printer.has_paper = False
    client.post("/pay")
    client.post("/pay")
    assert account(app) == (6, 0)


def test_a_crash_in_the_middle_changes_nothing(
    app: FastAPI, client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(self: object) -> None:
        raise RuntimeError("the power is gone at 10.0.0.7")

    monkeypatch.setattr("sqlalchemy.orm.Session.commit", fail)
    answer = client.post("/pay")
    monkeypatch.undo()
    assert answer.status_code == 500
    assert "10.0.0.7" not in answer.text
    assert account(app) == (10, 4)


def test_visitors_see_no_details(app: FastAPI, client: TestClient) -> None:
    app.state.door.works = app.state.printer.has_paper = False
    texts = client.get("/archive?name=eve").text + client.post("/pay").text
    assert "/dev/" not in texts
    assert "10.0.0.7" not in texts
