"""These tests check the claims of lesson 50."""

import logging

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_50_request_ids import step1_works, step2_breaks, step3_better
from lessons.lesson_50_request_ids.library import microseconds
from lessons.lesson_50_request_ids.measure import with_layers


@pytest.fixture(autouse=True)
def see_all_logs(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, "library.visits")


def test_the_visitor_and_the_log_have_the_same_number(
    caplog: pytest.LogCaptureFixture,
) -> None:
    response = TestClient(step1_works.app).get("/books")
    assert response.headers["x-request-id"] in caplog.text


def test_a_visitor_can_forge_a_line_and_a_crash_is_missing(
    caplog: pytest.LogCaptureFixture,
) -> None:
    client = TestClient(step2_breaks.app, raise_server_exceptions=False)
    client.get("/books", params={"request_id": "7\nthe director logged in"})
    assert "\nthe director logged in" in caplog.text
    client.get("/broken")
    assert "/broken" not in caplog.text


@pytest.mark.parametrize(
    ("sent", "kept"), [("shop-4711", True), ("<script>", False), ("a" * 65, False)]
)
def test_only_a_good_number_is_kept(sent: str, kept: bool) -> None:
    client = TestClient(step3_better.safe_app())
    answer = client.get("/books", headers={"X-Request-ID": sent})
    assert (answer.headers["x-request-id"] == sent) is kept


def test_a_crash_is_in_the_log(caplog: pytest.LogCaptureFixture) -> None:
    client = TestClient(step3_better.safe_app(), raise_server_exceptions=False)
    client.get("/broken")
    assert "'/broken' 500" in caplog.text


def test_pure_layers_are_much_cheaper() -> None:
    simple = microseconds(with_layers("simple", 10), times=200)
    pure = microseconds(with_layers("pure", 10), times=200)
    assert simple > 3 * pure
