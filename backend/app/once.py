"""Make something once, and share it. Also if many ask for it at the same moment."""

from collections.abc import Callable
from functools import lru_cache
from threading import Lock


def once[T](make: Callable[[], T]) -> Callable[[], T]:
    """Like lru_cache, but with a lock.

    lru_cache alone calls the function several times if several threads come before
    the first one is ready. Then each gets its own object (lesson 87).
    """
    lock, remembered = Lock(), lru_cache(make)

    def get() -> T:
        with lock:
            return remembered()

    get.__doc__ = make.__doc__
    return get
