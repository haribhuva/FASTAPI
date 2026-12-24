"""Tests for the errors that visitors see."""

from types import SimpleNamespace

import pytest
from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.exc import TimeoutError as PoolTimeoutError

from app.database import get_session
from app.errors import add_error_handlers, answer_surprise
from app.main import app as library_app


@pytest.mark.parametrize(
    ("path", "code"),
    [("/books/999999", "book_not_found"), ("/members/999999", "member_not_found")],
)
def test_a_missing_thing_has_its_own_code(
    client: TestClient, path: str, code: str
) -> None:
    response = client.get(path)
    assert response.status_code == 404
    assert response.json()["code"] == code


def test_a_422_names_the_field_but_does_not_repeat_the_value(
    client: TestClient,
) -> None:
    sent = {"name": "Asha", "email": "asha@example.com", "password": "my-secret-word"}
    response = client.post("/members", json=sent)
    assert response.status_code == 422
    assert response.json()["errors"][0]["where"] == ["body", "password"]
    assert "my-secret-word" not in response.text


def test_a_surprise_shows_a_number_and_no_details(
    caplog: pytest.LogCaptureFixture,
) -> None:
    small = FastAPI()
    add_error_handlers(small)

    @small.get("/")
    def fail() -> None:
        raise RuntimeError("the password is not-a-real-password")

    response = TestClient(small, raise_server_exceptions=False).get("/")
    assert response.status_code == 500
    assert "password" not in response.text
    assert response.json()["error_id"] in caplog.text


def test_a_full_pool_is_a_503_and_not_a_mistake(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    def nobody_is_free() -> None:
        raise PoolTimeoutError("QueuePool limit reached")

    monkeypatch.setitem(library_app.dependency_overrides, get_session, nobody_is_free)
    response = client.get("/books")
    assert (response.status_code, response.json()["code"]) == (503, "library_busy")
    assert response.headers["retry-after"] == "5"


@pytest.mark.parametrize(("sqlstate", "status"), [("55P03", 503), ("57014", 500)])
def test_only_a_busy_lock_is_a_503(sqlstate: str, status: int) -> None:
    class DriverError(Exception):
        pass

    small = FastAPI()
    add_error_handlers(small)

    @small.get("/")
    def fail() -> None:
        problem = DriverError()
        problem.sqlstate = sqlstate
        raise OperationalError("UPDATE books", {}, problem)

    client = TestClient(small, raise_server_exceptions=False)
    assert client.get("/").status_code == status


def test_a_surprise_on_the_internet_insists_on_https(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """This answer is made outside of our middleware, so it needs the header too."""
    request = Request({"type": "http", "method": "GET", "path": "/", "headers": []})
    production = SimpleNamespace(environment="production")
    monkeypatch.setattr("app.errors.get_settings", lambda: production)
    answer = answer_surprise(request, RuntimeError())
    assert "strict-transport-security" in answer.headers
