"""Tests for the layers around the app: browser rules and limits."""

import pytest
from fastapi.testclient import TestClient

from app.limits import Buckets, one_visitor
from app.main import MOST_BYTES, buckets

FRONTEND = "http://localhost:5173"


def test_only_our_frontend_may_read(client: TestClient) -> None:
    ours = client.get("/books", headers={"Origin": FRONTEND}).headers
    assert ours["access-control-allow-origin"] == FRONTEND
    strange = client.get("/books", headers={"Origin": "https://evil.example"}).headers
    assert "access-control-allow-origin" not in strange


def test_an_unknown_host_is_refused(client: TestClient) -> None:
    assert client.get("/", headers={"Host": "evil.example"}).status_code == 400


@pytest.mark.parametrize("path", ["/", "/nothing-here", "/docs"])
def test_every_answer_has_the_safe_headers(client: TestClient, path: str) -> None:
    headers = client.get(path).headers
    assert headers["x-content-type-options"] == "nosniff"
    assert headers["content-security-policy"] == "frame-ancestors 'none'"


def test_a_large_body_is_refused(client: TestClient) -> None:
    huge = b'{"title": "' + b"a" * MOST_BYTES + b'"}'
    headers = {"Content-Type": "application/json"}
    answer = client.post("/books", content=huge, headers=headers)
    assert answer.status_code == 413


def test_a_home_with_many_addresses_is_one_visitor() -> None:
    assert one_visitor("10.0.0.1") == "10.0.0.1"
    assert one_visitor("2001:db8:1:2:a::1") == one_visitor("2001:db8:1:2:b::2")
    assert one_visitor("2001:db8:1:2::1") != one_visitor("2001:db8:1:3::1")
    assert one_visitor("::ffff:10.0.0.1") == "10.0.0.1"
    assert one_visitor("testclient") == "testclient"


def test_a_greedy_visitor_must_wait(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(buckets, "size", 3)
    answers = [client.get("/", headers={"Origin": FRONTEND}) for _ in range(4)]
    assert [answer.status_code for answer in answers] == [200, 200, 200, 429]
    assert answers[3].headers["retry-after"] == "1"
    # The frontend must be able to read the refusal too.
    assert answers[3].headers["access-control-allow-origin"] == FRONTEND
    assert "x-request-id" in answers[3].headers


def test_a_bucket_fills_up_again_and_old_ones_are_forgotten() -> None:
    now = [0.0]
    small = Buckets(size=2, each_second=0.5, clock=lambda: now[0], most_visitors=3)
    assert [small.wait_for("asha") for _ in range(3)] == [0, 0, 2]
    now[0] = 2.0
    assert small.wait_for("asha") == 0
    for number in range(10):
        small.wait_for(str(number))
    assert len(small.buckets) == 3


@pytest.mark.parametrize(
    ("headers", "allowed"),
    [
        ({}, True),  # a program such as curl
        ({"Origin": "https://localhost"}, True),
        ({"Origin": FRONTEND, "Sec-Fetch-Site": "same-site"}, True),
        ({"Sec-Fetch-Site": "same-origin"}, True),
        ({"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"}, False),
        ({"Origin": "null"}, False),
        ({"Origin": "http://localhost", "Sec-Fetch-Site": "cross-site"}, False),
        ({"Origin": "https://evil.localhost"}, False),
        ({"Sec-Fetch-Site": "cross-site"}, False),
        ({"Sec-Fetch-Site": "same-site"}, False),
    ],
)
def test_foreign_pages_cannot_change_anything(
    client: TestClient, headers: dict[str, str], allowed: bool
) -> None:
    answer = client.post("/logout", headers=headers)
    assert answer.status_code == (204 if allowed else 403)
    assert client.get("/books", headers=headers).status_code == 200
