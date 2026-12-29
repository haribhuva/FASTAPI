"""Several copies of the app count together, and each one can also count alone."""

import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.cache import Cache, connect
from app.limits import Buckets, LoginGuard, RateLimit
from app.practice_redis import NoRedisError, practice_cache


@pytest.fixture
def shared() -> Iterator[Cache]:
    try:
        with practice_cache() as cache:
            yield cache
    except NoRedisError as error:
        pytest.skip(str(error))


def test_two_copies_have_one_bucket(shared: Cache) -> None:
    copies = [Buckets(5, 0.01, shared=shared, name="test") for _ in range(2)]
    with ThreadPoolExecutor(8) as pool:
        waits = list(pool.map(lambda n: copies[n % 2].wait_for("asha"), range(40)))
    assert waits.count(0) == 5
    assert copies[0].wait_for("ravi") == 0


def test_a_shared_bucket_fills_up_again_and_disappears(shared: Cache) -> None:
    small = Buckets(2, 10, shared=shared, name="test")
    assert [small.wait_for("asha") for _ in range(2)] == [0, 0]
    assert 0 < small.wait_for("asha") <= 0.1
    time.sleep(0.12)
    assert small.wait_for("asha") == 0
    # A full bucket and no bucket are the same, so Redis may forget it.
    assert shared.client is not None
    assert 0 < shared.client.ttl(small.key("asha")) <= 1


def test_the_login_guard_is_shared_and_shows_no_address(shared: Cache) -> None:
    one, other = LoginGuard(shared=shared), LoginGuard(shared=shared)
    guesses = [
        copy.wait_for("10.0.0.1", "asha@example.com") for copy in [one, other] * 3
    ]
    assert guesses[:5] == [0] * 5
    assert guesses[5] > 50
    other.was_right("10.0.0.1", "asha@example.com")
    assert one.wait_for("10.0.0.1", "asha@example.com") == 0
    assert shared.client is not None
    keys = list(shared.client.scan_iter(match=shared.prefix + "*"))
    assert len(keys) == 2
    assert not any(b"asha" in key or b"10.0.0.1" in key for key in keys)


def test_without_redis_each_copy_counts_alone() -> None:
    nobody = Cache(connect("redis://127.0.0.1:1/0"))
    lonely = Buckets(2, 0.01, shared=nobody, name="test")
    assert [lonely.wait_for("asha") > 0 for _ in range(4)] == [False, False, True, True]


def test_the_middleware_works_with_redis(shared: Cache) -> None:
    app = FastAPI()
    app.add_middleware(RateLimit, buckets=Buckets(2, 0.01, shared=shared, name="test"))
    client = TestClient(app)
    codes = [client.get("/").status_code for _ in range(3)]
    assert codes == [404, 404, 429]
