"""These tests check the claims of lesson 49."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_49_middleware import step1_works, step2_breaks, step3_better


def test_middleware_sees_every_request_even_a_404() -> None:
    step1_works.visits.clear()
    client = TestClient(step1_works.app)
    assert client.get("/books").headers["x-library"] == "Smart Library"
    assert client.get("/nothing-here").headers["x-library"] == "Smart Library"
    assert step1_works.visits[:3] == ["in:  GET /books", "     list_books", "out: 200"]


def test_an_http_exception_in_middleware_becomes_a_500() -> None:
    client = TestClient(step2_breaks.app, raise_server_exceptions=False)
    assert client.get("/office/report").status_code == 500


def test_a_new_address_walks_past_the_guard() -> None:
    client = TestClient(step2_breaks.app)
    assert client.get("/reports/office").status_code == 200


@pytest.fixture
def client() -> Iterator[TestClient]:
    step3_better.app.state.closed = False
    yield TestClient(step3_better.app)
    step3_better.app.state.closed = False


@pytest.mark.parametrize("path", ["/office/report", "/reports/office"])
def test_the_rule_belongs_to_the_route(client: TestClient, path: str) -> None:
    assert client.get(path).status_code == 401
    assert client.get(path, headers={"X-Office-Key": "any"}).status_code == 200


def test_the_outer_layer_sees_the_answer_of_the_inner_one(client: TestClient) -> None:
    step3_better.app.state.closed = True
    response = client.get("/office/report")
    assert response.status_code == 503
    assert response.headers["x-library"] == "Smart Library"
