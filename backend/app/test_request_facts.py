"""Tests for request numbers and the log of visits."""

import logging

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.errors import add_error_handlers
from app.request_facts import RequestFacts, request_id


def test_every_answer_has_a_number(client: TestClient) -> None:
    first = client.get("/").headers["x-request-id"]
    second = client.get("/nothing-here").headers["x-request-id"]
    assert len(first) == 32
    assert first != second


def test_a_good_number_from_outside_is_kept(client: TestClient) -> None:
    response = client.get("/", headers={"X-Request-ID": "shop-4711"})
    assert response.headers["x-request-id"] == "shop-4711"


@pytest.mark.parametrize("forged", ["short", "x" * 65, "<script>123</script>"])
def test_a_strange_number_is_replaced(client: TestClient, forged: str) -> None:
    response = client.get("/", headers={"X-Request-ID": forged})
    assert response.headers["x-request-id"] != forged


def test_a_visit_is_one_line_even_with_a_line_break_in_the_path(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    client.get("/a%0Aforged line")
    lines = [r.getMessage() for r in caplog.records if r.name == "library.visits"]
    assert len(lines) == 1
    assert "\n" not in lines[0]


def test_a_crash_is_logged_and_has_the_same_number_everywhere(
    caplog: pytest.LogCaptureFixture,
) -> None:
    app = FastAPI()
    add_error_handlers(app)
    app.add_middleware(RequestFacts)
    seen = []

    @app.get("/")
    def fail() -> None:
        seen.append(request_id.get())
        raise RuntimeError("the shelf fell down")

    caplog.set_level(logging.INFO, "library")
    response = TestClient(app, raise_server_exceptions=False).get("/")
    number = response.headers["x-request-id"]
    assert response.status_code == 500
    assert response.json()["error_id"] == number
    assert seen == [number]
    assert number in caplog.text
