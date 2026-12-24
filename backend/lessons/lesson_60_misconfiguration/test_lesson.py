"""The attacker's tests. TRY=step2_breaks runs them against the weak version."""

import importlib
import os

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_60_misconfiguration.library import Settings
from lessons.lesson_60_misconfiguration.step3_better import problems

step = os.environ.get("TRY", "step3_better")
module = importlib.import_module(f"lessons.lesson_60_misconfiguration.{step}")

GOOD = {
    "environment": "production",
    "admin_password": "seven quiet otters",
    "allowed_hosts": ["library.example"],
    "secure_cookies": True,
}


@pytest.fixture
def client() -> TestClient:
    app = module.make_public_app(Settings(**GOOD))
    return TestClient(app, raise_server_exceptions=False)


def test_dangerous_settings_do_not_start() -> None:
    with pytest.raises(Exception, match="debug must be off"):
        module.make_public_app(Settings(environment="production", debug=True))


def test_the_public_cannot_see_the_list_of_routes(client: TestClient) -> None:
    for path in ("/docs", "/redoc", "/openapi.json"):
        assert client.get(path).status_code == 404


def test_an_error_page_shows_nothing(client: TestClient) -> None:
    answer = client.get("/books/99")
    assert (answer.status_code, answer.text) == (500, "Internal Server Error")


@pytest.mark.parametrize(
    "change",
    [
        {"debug": True},
        {"admin_password": "admin"},
        {"admin_password": "short"},
        {"allowed_hosts": ["*"]},
        {"secure_cookies": False},
    ],
)
def test_each_dangerous_setting_is_found(change: dict) -> None:
    assert problems(Settings(**GOOD)) == []
    found = problems(Settings(**(GOOD | change)))
    assert found
    assert "short" not in " ".join(found)


def test_on_your_own_computer_everything_is_allowed() -> None:
    assert problems(Settings(debug=True)) == []
