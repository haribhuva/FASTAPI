"""Measure many waits, in turn and together.

You only need to run this file. You do not need to understand each line.
"""

import asyncio
import statistics
import time
from collections.abc import Awaitable, Callable

WAIT = 0.01


async def in_turn(count: int) -> None:
    for _ in range(count):
        await asyncio.sleep(WAIT)


async def together(count: int) -> None:
    await asyncio.gather(*[asyncio.sleep(WAIT) for _ in range(count)])


async def middle_time(work: Callable[[int], Awaitable[None]], count: int) -> float:
    times = []
    for _ in range(5):
        start = time.perf_counter()
        await work(count)
        times.append((time.perf_counter() - start) * 1_000)
    return statistics.median(times)


async def main() -> None:
    print("Each wait is 10 ms. The times are in ms.")
    for count in (1, 10, 100, 1_000):
        # 1,000 waits in turn would take 10 seconds a round, so we skip that one.
        slow = (
            f"{await middle_time(in_turn, count):8.1f}" if count <= 100 else "       -"
        )
        fast = await middle_time(together, count)
        print(f"{count:5} waits: in turn {slow}   together {fast:6.1f}")


if __name__ == "__main__":
    asyncio.run(main())
