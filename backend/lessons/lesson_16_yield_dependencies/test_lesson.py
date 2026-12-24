"""Proves the claims made in lesson 16."""

import asyncio
from collections.abc import Iterator
from typing import Annotated

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_16_yield_dependencies import (
    measure,
    step1_works,
    step2_breaks,
    step3_better,
)

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app, raise_server_exceptions=False)

KEYS = ["key A", "key B"]


@pytest.fixture(autouse=True)
def put_the_keys_back() -> Iterator[None]:
    yield
    for step in (step1_works, step2_breaks, step3_better):
        step.FREE_KEYS[:] = KEYS


def test_a_good_visit_gives_the_key_back() -> None:
    assert works.get("/room").json() == {"message": "You opened the room with key B"}
    assert step1_works.FREE_KEYS == KEYS


def test_two_simple_mistakes_close_the_broken_room() -> None:
    statuses = [broken.get(f"/room/{seat}").status_code for seat in (5, 99, 99, 5)]
    assert statuses == [200, 404, 404, 503]
    assert step2_breaks.FREE_KEYS == []


def test_the_better_room_survives_every_mistake() -> None:
    seats = (5, 99, 99, 5, 13, 13, 5)
    statuses = [better.get(f"/room/{seat}").status_code for seat in seats]
    assert statuses == [200, 404, 404, 200, 500, 500, 200]
    assert step3_better.FREE_KEYS == KEYS


@pytest.mark.parametrize("raise_again", [True, False])
def test_a_caught_error_must_be_raised_again(raise_again: bool) -> None:
    app = FastAPI()

    def lend() -> Iterator[None]:
        try:
            yield
        except RuntimeError:
            if raise_again:
                raise

    @app.get("/", dependencies=[Depends(lend)])
    def fail() -> None:
        raise RuntimeError("the real reason")

    quiet = TestClient(app, raise_server_exceptions=False)
    assert quiet.get("/").status_code == 500
    with pytest.raises(RuntimeError) as caught:
        TestClient(app).get("/")
    assert ("the real reason" in str(caught.value)) is raise_again


def test_even_bad_input_loses_a_key() -> None:
    statuses = [broken.get(f"/room/{seat}").status_code for seat in ("abc", "abc", 5)]
    assert statuses == [422, 422, 503]


def test_the_last_one_taken_comes_back_first() -> None:
    app = FastAPI()
    events = []

    def lend_room() -> Iterator[str]:
        yield "room"
        events.append("room")

    def lend_lamp(room: Annotated[str, Depends(lend_room)]) -> Iterator[str]:
        yield "lamp"
        events.append("lamp")

    @app.get("/", dependencies=[Depends(lend_lamp)])
    def visit() -> None:
        pass

    TestClient(app).get("/")
    assert events == ["lamp", "room"]


def test_function_scope_gives_the_key_back_before_a_slow_answer() -> None:
    asyncio.run(measure.ask("/normal"))
    asyncio.run(measure.ask("/early"))
    normal, early = measure.seconds_away[-2:]
    assert normal >= 1
    assert early < 0.5
