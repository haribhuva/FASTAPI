"""These tests check the claims of lesson 52."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_52_limits.library import Clock
from lessons.lesson_52_limits.step1_works import FixedWindow
from lessons.lesson_52_limits.step2_breaks import who
from lessons.lesson_52_limits.step3_better import Buckets, safe_app


def test_a_fixed_window_stops_the_sixth_request() -> None:
    limiter = FixedWindow(limit=5, seconds=60, clock=Clock())
    assert [limiter.allow("asha") for _ in range(6)] == [True] * 5 + [False]
    assert limiter.allow("ben")


def test_at_the_edge_of_a_window_twice_as_many_get_through() -> None:
    clock = Clock()
    clock.now = 1_199.9
    limiter = FixedWindow(limit=5, seconds=60, clock=clock)
    allowed = sum(limiter.allow("asha") for _ in range(5))
    clock.move(0.2)
    assert allowed + sum(limiter.allow("asha") for _ in range(5)) == 10


def test_a_believed_header_makes_the_limit_useless() -> None:
    limiter = FixedWindow(limit=5, seconds=60, clock=Clock())
    visitors = [who({"X-Forwarded-For": f"10.0.0.{n}"}, "same") for n in range(50)]
    assert all(limiter.allow(visitor) for visitor in visitors)


def test_a_bucket_gives_no_double_portion() -> None:
    clock = Clock()
    clock.now = 1_199.9
    buckets = Buckets(size=5, each_second=5 / 60, clock=clock)
    got = sum(buckets.wait_for("asha") == 0 for _ in range(10))
    clock.move(0.2)
    got += sum(buckets.wait_for("asha") == 0 for _ in range(10))
    assert got == 5
    clock.move(12)
    assert buckets.wait_for("asha") == 0
    assert buckets.wait_for("asha") == pytest.approx(12, abs=1)


def test_the_memory_has_a_limit() -> None:
    buckets = Buckets(size=5, each_second=1, most_visitors=100)
    for n in range(1_000):
        buckets.wait_for(str(n))
    assert len(buckets.buckets) == 100


def test_the_app_says_429_and_413() -> None:
    client = TestClient(safe_app(Buckets(size=3, each_second=0.1)))
    pieces = (b"a" * 100_000 for _ in range(20))
    json = {"Content-Type": "application/json"}
    assert client.post("/reviews", content=pieces, headers=json).status_code == 413
    assert client.post("/reviews", json={"text": "Good"}).status_code == 200
    assert client.get("/books").status_code == 200
    refused = client.get("/books")
    assert refused.status_code == 429
    assert int(refused.headers["retry-after"]) in (9, 10)
