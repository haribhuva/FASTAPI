import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import lru_cache

from app.once import once


def slow() -> object:
    time.sleep(0.05)
    return object()


def test_many_at_once_get_the_same_thing() -> None:
    def made_by(get: Callable[[], object]) -> int:
        with ThreadPoolExecutor(5) as pool:
            return len({id(thing) for thing in pool.map(lambda _: get(), range(5))})

    assert made_by(once(slow)) == 1
    assert made_by(lru_cache(slow)) > 1  # so the lock is really needed
