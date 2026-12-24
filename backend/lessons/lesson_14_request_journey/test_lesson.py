"""Proves the claims made in lesson 14."""

import asyncio
import json

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_14_request_journey import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app, raise_server_exceptions=False)
better = TestClient(step3_better.app)

GOOD = {"title": "Dune", "pages": 412}


def test_the_hand_made_app_answers() -> None:
    assert works.get("/books/1").json() == {"id": 1, "title": "Dune"}
    assert works.get("/books/9").status_code == 404


def test_the_hand_made_app_does_not_check() -> None:
    assert broken.post("/books", json=GOOD | {"title": ""}).status_code == 201
    with pytest.raises(KeyError):
        TestClient(step2_breaks.app).post("/books", json={"title": "Dune"})


async def send_in_two_pieces(app) -> list[dict]:  # noqa: ANN001
    """Call the app as Uvicorn does when a large body comes in two pieces."""
    body = json.dumps(GOOD).encode()
    pieces = [
        {"type": "http.request", "body": body[:10], "more_body": True},
        {"type": "http.request", "body": body[10:], "more_body": False},
    ]
    sent = []

    async def receive() -> dict:
        return pieces.pop(0)

    async def send(message: dict) -> None:
        sent.append(message)

    scope = {
        "type": "http",
        "method": "POST",
        "path": "/books",
        "raw_path": b"/books",
        "root_path": "",
        "scheme": "http",
        "http_version": "1.1",
        "query_string": b"",
        "headers": [(b"content-type", b"application/json")],
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
    }
    await app(scope, receive, send)
    return sent


def test_only_the_hand_made_app_fails_when_a_body_comes_in_pieces() -> None:
    with pytest.raises(json.JSONDecodeError):
        asyncio.run(send_in_two_pieces(step2_breaks.app))
    sent = asyncio.run(send_in_two_pieces(step3_better.app))
    assert sent[0]["status"] == 201


def steps(text: str) -> list[str]:
    return [line[0] for line in text.splitlines()]


def test_a_good_book_makes_the_whole_journey(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert better.post("/books", json=GOOD).status_code == 201
    out = capsys.readouterr().out
    assert steps(out) == ["1", "2", "3", "4", "5", "6"]
    assert "4. Our function runs                       [helper thread]" in out


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ('{"title": "", "pages": 412}', ["1", "2", "5", "6"]),
        ('{"title": "Emma", "pages": 0}', ["1", "2", "3", "5", "6"]),
        ('{"title": "Emma", "pages": 474', ["1", "2", "5", "6"]),
    ],
)
def test_a_refused_book_never_reaches_our_function(
    capsys: pytest.CaptureFixture[str], body: str, expected: list[str]
) -> None:
    headers = {"content-type": "application/json"}
    assert better.post("/books", content=body, headers=headers).status_code == 422
    assert steps(capsys.readouterr().out) == expected


def test_a_wrong_path_stops_before_the_body(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert better.get("/boks").status_code == 404
    assert steps(capsys.readouterr().out) == ["1", "5", "6"]
