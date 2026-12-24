"""These tests check the claims of lesson 51."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_51_browser_rules.library import (
    FRONTEND,
    STRANGER,
    make_app,
    may_page_read,
)
from lessons.lesson_51_browser_rules.step1_works import friendly_app
from lessons.lesson_51_browser_rules.step2_breaks import open_app
from lessons.lesson_51_browser_rules.step3_better import SAFE_HEADERS, safe_app


@pytest.fixture
def client() -> TestClient:
    return TestClient(safe_app(), base_url="http://localhost")


def test_only_the_listed_page_may_read() -> None:
    assert not may_page_read(make_app(), FRONTEND)
    assert may_page_read(friendly_app(), FRONTEND)
    assert not may_page_read(friendly_app(), STRANGER)


def test_a_star_with_cookies_opens_the_door_for_everybody() -> None:
    assert may_page_read(open_app(), STRANGER)


def test_cors_does_not_stop_a_request() -> None:
    answer = TestClient(friendly_app()).get("/books", headers={"Origin": STRANGER})
    assert answer.status_code == 200
    assert len(answer.json()) == 100


def test_the_preflight_names_what_is_allowed(client: TestClient) -> None:
    ask = {"Origin": FRONTEND, "Access-Control-Request-Method": "DELETE"}
    assert client.options("/books", headers=ask).status_code == 200
    ask["Origin"] = STRANGER
    assert client.options("/books", headers=ask).status_code == 400


def test_a_forged_host_is_refused_with_safe_headers(client: TestClient) -> None:
    answer = client.post("/forgotten-password", headers={"Host": "evil.example"})
    assert answer.status_code == 400
    for name, value in SAFE_HEADERS.items():
        assert answer.headers[name] == value


def test_large_answers_are_packed_and_small_ones_are_not(client: TestClient) -> None:
    packed = client.get("/books")
    assert packed.headers["content-encoding"] == "gzip"
    assert int(packed.headers["content-length"]) < len(packed.content) / 5
    assert "content-encoding" not in client.get("/my-loans").headers
