"""The attacker's tests. TRY=step1_works runs them against the weak version."""

import importlib
import os

import pytest
from fastapi.testclient import TestClient

step = os.environ.get("TRY", "step3_better")
app = importlib.import_module(f"lessons.lesson_69_api_top10.{step}").app
client = TestClient(app, raise_server_exceptions=False)

INVENTORY = {("get", "/me"), ("patch", "/me"), ("put", "/books/{isbn}")}


def test_no_secret_leaves_the_app() -> None:
    assert "password" not in client.get("/me").text
    assert "argon2" not in client.get("/me").text


@pytest.mark.parametrize("change", [{"is_librarian": True}, {"password_hash": "x"}])
def test_nobody_changes_what_is_not_theirs(change: dict[str, object]) -> None:
    answer = client.patch("/me", json={"name": "Asha"} | change)
    assert answer.status_code == 422


def test_the_name_can_be_changed() -> None:
    assert client.patch("/me", json={"name": "Asha B."}).json()["name"] == "Asha B."


def test_we_know_all_our_routes() -> None:
    routes = {
        (method, path)
        for path, methods in app.openapi()["paths"].items()
        for method in methods
    }
    assert routes == INVENTORY


def test_a_bad_answer_of_a_partner_is_not_saved() -> None:
    assert client.put("/books/978").json()["title"] == "Dune"
    assert client.put("/books/666").status_code == 502
