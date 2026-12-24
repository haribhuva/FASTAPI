"""These tests check the claims of lesson 57."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_57_roles_scopes import step1_works
from lessons.lesson_57_roles_scopes.app_with_scopes import make_app
from lessons.lesson_57_roles_scopes.step2_breaks import (
    believe_the_token,
    grant_everything,
    log_in,
)
from lessons.lesson_57_roles_scopes.step3_better import grant, still_allowed


@pytest.mark.parametrize(
    ("name", "status"), [("x", 401), ("asha", 403), ("libby", 204)]
)
def test_a_role_opens_a_route(name: str, status: int) -> None:
    client = TestClient(step1_works.app)
    assert client.delete("/books/1", headers={"X-Name": name}).status_code == status


def test_whoever_asks_gets_everything_in_the_bad_app() -> None:
    client = TestClient(make_app(grant_everything, believe_the_token))
    asha = log_in(client, "asha", "books:write")
    assert client.delete("/books/1", headers=asha).status_code == 204


@pytest.fixture
def client() -> TestClient:
    return TestClient(make_app(grant, still_allowed))


def test_a_member_never_gets_more_than_the_role_allows(client: TestClient) -> None:
    form = {"username": "asha", "password": "password of asha", "scope": "books:write"}
    assert client.post("/token", data=form).json()["scope"] == ""
    asha = log_in(client, "asha", "books:write")
    assert client.delete("/books/1", headers=asha).status_code == 403
    assert client.get("/me", headers=asha).json() == "asha"


def test_a_token_may_have_less_than_the_role(client: TestClient) -> None:
    report = log_in(client, "libby", "loans:read")
    assert client.get("/loans", headers=report).status_code == 200
    assert client.delete("/books/1", headers=report).status_code == 403


def test_a_lost_role_counts_at_once(client: TestClient) -> None:
    libby = log_in(client, "libby", "books:write")
    client.app.state.roles["libby"] = "member"
    assert client.delete("/books/1", headers=libby).status_code == 403
    del client.app.state.roles["libby"]
    assert client.get("/me", headers=libby).status_code == 401


def test_without_a_token_it_is_a_401(client: TestClient) -> None:
    for headers in ({}, {"Authorization": "Bearer nonsense"}):
        answer = client.get("/loans", headers=headers)
        assert answer.status_code == 401
        assert answer.headers["www-authenticate"].startswith("Bearer")
