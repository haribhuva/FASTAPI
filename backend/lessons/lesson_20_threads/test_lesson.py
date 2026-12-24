"""Proves the claims made in lesson 20."""

import asyncio
import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import httpx2
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_20_threads import step1_works, step2_breaks, step3_better


@pytest.fixture(autouse=True)
def put_the_copy_back() -> Iterator[None]:
    step2_breaks.COPIES["left"] = 1
    step3_better.COPIES["left"] = 1
    yield


def test_visitor_41_needs_a_second_round() -> None:
    assert step1_works.ask_with_threads(40, threads=40) < 0.95
    assert step1_works.ask_with_threads(41, threads=40) >= 1


async def seconds_for_quick(app: FastAPI) -> float:
    """Send 45 slow requests, and then time a quick one beside them."""
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as web:
        slow = [asyncio.create_task(web.get("/slow")) for _ in range(45)]
        await asyncio.sleep(0.2)
        start = time.perf_counter()
        assert (await web.get("/quick")).status_code == 200
        seconds = time.perf_counter() - start
        for task in slow:
            task.cancel()
        await asyncio.gather(*slow, return_exceptions=True)
        return seconds


def test_a_full_pool_delays_only_the_broken_version() -> None:
    assert asyncio.run(seconds_for_quick(step2_breaks.app)) > 0.5
    assert asyncio.run(seconds_for_quick(step3_better.app)) < 0.5


def lend_to_ten(module: object) -> int:
    with ThreadPoolExecutor(10) as pool:
        futures = [pool.submit(module.borrow) for _ in range(10)]
        return sum("Enjoy" in future.result()["message"] for future in futures)


def test_only_the_lock_protects_the_last_copy() -> None:
    assert lend_to_ten(step2_breaks) > 1
    assert lend_to_ten(step3_better) == 1
    assert step3_better.COPIES["left"] == 0


def test_another_process_gives_the_same_total() -> None:
    expected = sum(range(5_000_000))
    with TestClient(step3_better.app) as client:
        assert client.get("/count").json() == {"total": expected}
