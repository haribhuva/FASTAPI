"""Tests for the errors that visitors see."""

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import add_error_handlers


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
