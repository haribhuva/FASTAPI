"""Proves the claims made in lesson 22."""

import asyncio
from collections.abc import Iterator

import pytest
from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient

from lessons.lesson_22_streaming import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app)


@pytest.fixture(autouse=True)
def empty_desks() -> Iterator[None]:
    yield
    step2_breaks.VISITORS.clear()
    step3_better.desk.visitors.clear()


def test_the_lines_come_one_by_one() -> None:
    lines = step1_works.catalogue_lines()
    assert next(lines) == "id,title\n"
    assert next(lines) == "1,Book 1\n"


def test_the_queue_sends_one_event_for_each_step() -> None:
    response = works.get("/queue")
    assert response.headers["content-type"].startswith("text/event-stream")
    found = [line for line in response.text.splitlines() if line.startswith("data")]
    assert found == ["data: 3", "data: 2", "data: 1", "data: 0"]


def test_the_desk_answers_several_times() -> None:
    with works.websocket_connect("/desk") as visitor:
        for text in ("hello", "again"):
            visitor.send_text(text)
            assert visitor.receive_text() == f"The librarian read: {text}"


def test_an_error_in_a_stream_comes_after_status_200() -> None:
    quiet = TestClient(step2_breaks.app, raise_server_exceptions=False)
    response = quiet.get("/short.csv")
    assert response.status_code == 200
    assert response.text == "id,title\n1,Dune\n"


def test_both_catalogues_are_the_same() -> None:
    assert better.get("/catalogue.csv").text == broken.get("/catalogue.csv").text


def test_everybody_hears_and_a_leaving_visitor_is_forgotten() -> None:
    # Inside "with", both visitors share one event loop, as on a real server.
    with better, better.websocket_connect("/desk") as first:
        with better.websocket_connect("/desk") as second:
            second.send_text("hello")
            assert first.receive_text() == second.receive_text() == "hello"
        first.send_text("still here")
        assert first.receive_text() == "still here"
        assert len(step3_better.desk.visitors) == 1


class GoneVisitor:
    async def send_text(self, text: str) -> None:
        raise WebSocketDisconnect


class SlowVisitor:
    async def send_text(self, text: str) -> None:
        await asyncio.sleep(60)


class GoodVisitor:
    def __init__(self) -> None:
        self.heard: list[str] = []

    async def send_text(self, text: str) -> None:
        self.heard.append(text)


def test_one_bad_visitor_does_not_disturb_the_others(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(step3_better, "SECONDS_TO_SEND", 0.05)
    desk = step3_better.Desk()
    good = GoodVisitor()
    desk.visitors = {GoneVisitor(), SlowVisitor(), good}
    asyncio.run(desk.tell_all("hello"))
    assert good.heard == ["hello"]
    assert desk.visitors == {good}


def test_a_long_message_is_refused_and_not_passed_on() -> None:
    with better.websocket_connect("/desk") as visitor:
        visitor.send_text("x" * 501)
        assert visitor.receive_text() == "Please write a shorter message"
