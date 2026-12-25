"""Step 3: a limit for each try and for all, longer waits, and some chance."""

import random
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from lessons.lesson_74_retries.library import BusyError, OtherLibrary, WeakServer


def waits(
    tries: int,
    first: float = 0.1,
    most: float = 5.0,
    dice: Callable[[float, float], float] = random.uniform,
) -> list[float]:
    """How long to wait before each new try: twice as long each time, with chance."""
    return [dice(0, min(most, first * 2**n)) for n in range(tries - 1)]


def politely[T](
    ask: Callable[[], T],
    tries: int = 4,
    in_total: float = 2.0,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Ask again only after errors that may pass, and not longer than in_total."""
    ends = time.monotonic() + in_total
    for wait in [*waits(tries), None]:
        try:
            return ask()
        except BusyError, TimeoutError:
            # The visitor is waiting for us. Better an honest "no" than a late one.
            if wait is None or time.monotonic() + wait > ends:
                raise
            sleep(wait)
    raise AssertionError("the loop always returns or raises")


def within[T](seconds: float, work: Callable[[], T]) -> T:
    """Wait at most so long for an answer.

    Real tools for the network have their own time limit. Use that one. Here, the
    pretend library has none, so a helper thread does the waiting.
    """
    helper = ThreadPoolExecutor(1)
    try:
        return helper.submit(work).result(timeout=seconds)
    finally:
        helper.shutdown(wait=False)


if __name__ == "__main__":
    print(politely(lambda: OtherLibrary().find("Dune")))
    slow = OtherLibrary(seconds=1.0)
    start = time.perf_counter()
    try:
        within(0.2, lambda: slow.find("Dune"))
    except TimeoutError:
        print(f"gave up after {time.perf_counter() - start:.1f} s")

    print("longest waits:", waits(6, dice=lambda low, high: high))
    dice = random.Random(74)
    crowd = [waits(6, first=0.5, dice=dice.uniform) for _ in range(200)]
    asked, served, most = WeakServer().play(200, crowd)
    print(f"200 visitors, with chance: {asked} requests, {served} served")
