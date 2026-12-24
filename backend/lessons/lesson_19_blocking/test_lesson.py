"""Proves the claims made in lesson 19. The tools run without a real server."""

import asyncio
import logging
import time

import httpx2
import pytest
from fastapi import FastAPI

from lessons.lesson_19_blocking import step1_works, step2_breaks, step3_better


async def seconds_until_quick(app: FastAPI, slow_path: str) -> float:
    """Ask the slow page, then the quick one, and time the quick one."""
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as web:
        start = time.perf_counter()
        slow = asyncio.create_task(web.get(slow_path))
        await asyncio.sleep(0.05)
        assert (await web.get("/quick")).status_code == 200
        seconds = time.perf_counter() - start
        assert (await slow).json() == {"message": "At last"}
        return seconds


@pytest.mark.parametrize(
    ("step", "path", "freezes"),
    [
        (step1_works, "/slow", False),
        (step2_breaks, "/slow", True),
        (step3_better, "/slow", False),
        (step3_better, "/slow-mixed", False),
    ],
)
def test_only_the_blocking_async_page_freezes_the_quick_one(
    step: object, path: str, freezes: bool
) -> None:
    seconds = asyncio.run(seconds_until_quick(step.app, path))
    assert (seconds >= 2) is freezes


def test_python_can_report_a_job_that_keeps_the_turn(
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.WARNING, logger="asyncio"):
        asyncio.run(step2_breaks.slow(), debug=True)
    assert "Executing" in caplog.text
    assert "took 2." in caplog.text
