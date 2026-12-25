"""These tests check the claims of lesson 100."""

import asyncio
import socket
import threading
import time
from collections import Counter
from collections.abc import Iterator

import pytest
from sqlalchemy import text

from app.load_test import Report, Visit, percentile, send_visitors, show
from lessons.lesson_100_load_test import step1_works
from lessons.lesson_100_load_test.library import (
    ADDRESS,
    SMALL,
    mixed_visitors,
    practice_library,
    running_app,
)
from lessons.lesson_100_load_test.step3_better import Goal, find_limit

ANSWER = b"HTTP/1.1 200 OK\r\nConnection: close\r\nContent-Length: 2\r\n\r\nok"


def report(wanted: float, waits: list[float], bad: int = 0) -> Report:
    results = Counter({"good": len(waits) - bad, "503": bad})
    return Report(wanted, 1.0, {"all": waits}, results)


def test_percentiles() -> None:
    times = list(range(1, 101))
    assert [percentile(times, one) for one in (50, 95, 99)] == [50, 95, 99]


@pytest.mark.parametrize("address", ["http://library.example", "https://127.0.0.1"])
def test_only_our_own_app(address: str) -> None:
    with pytest.raises(ValueError, match="Only your own app"):
        asyncio.run(send_visitors(address, lambda: Visit("a", "/"), 1, 1))


@pytest.fixture
def slow_door() -> Iterator[str]:
    """It serves one visitor at a time, and each needs 50 ms."""
    door = socket.create_server(("127.0.0.1", 0), backlog=100)

    def serve() -> None:
        while True:
            try:
                line, _ = door.accept()
            except OSError:
                return
            with line:
                line.recv(4096)
                time.sleep(0.05)
                line.sendall(ANSWER)

    threading.Thread(target=serve, daemon=True).start()
    yield f"http://127.0.0.1:{door.getsockname()[1]}"
    door.close()


def test_the_tester_does_not_wait_politely(slow_door: str) -> None:
    """40 come each second, and 20 can be served. So the queue must be seen."""
    seen = asyncio.run(send_visitors(slow_door, lambda: Visit("a", "/"), 40, 0.5))
    assert max(seen.all_waited) > 400


def test_the_goal_needs_both_numbers() -> None:
    goal = Goal(p95=200, failed=0.001)
    assert goal.is_met(report(10, [100] * 100))
    assert not goal.is_met(report(10, [300] * 100))
    assert not goal.is_met(report(10, [100] * 100, bad=1))


def test_we_stop_at_the_first_speed_that_is_too_much() -> None:
    tried = []

    def try_it(speed: float) -> Report:
        tried.append(speed)
        return report(speed, [speed * 2] * 100)

    good, _ = find_limit(try_it, [60, 80, 120, 160], Goal())
    assert (good, tried) == (80, [60, 80, 120])


def test_the_search_uses_the_index() -> None:
    question = "EXPLAIN SELECT id FROM books WHERE title ILIKE '%Tolstoy%'"
    with practice_library(SMALL) as engine, engine.begin() as connection:
        connection.execute(text("SET LOCAL enable_seqscan = off"))
        plan = "\n".join(connection.scalars(text(question)))
    assert "ix_books_title_parts" in plan


def test_the_real_app_serves_mixed_visitors(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with practice_library(SMALL) as engine, running_app(engine):
        speed, _ = step1_works.one_after_another(50)
        assert speed > 1
        seen = asyncio.run(send_visitors(ADDRESS, mixed_visitors(SMALL), 20, 2))
    assert seen.results == Counter({"good": 40})
    show(seen)
    assert "20 came each second" in capsys.readouterr().out
