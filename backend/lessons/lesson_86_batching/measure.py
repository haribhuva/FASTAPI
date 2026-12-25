"""More answers in a second, or a shorter wait? With few and with many visitors."""

import asyncio
import statistics
import time

from lessons.lesson_86_batching.library import HeavyModel, make_rows
from lessons.lesson_86_batching.step3_better import Batcher, running

QUESTIONS = 3_000


async def visit(visitors: int, size: int, seconds: float) -> tuple[float, float]:
    """Each visitor asks again as soon as there is an answer."""
    rows = make_rows(64)
    times: list[float] = []
    questions = QUESTIONS if visitors > 1 else 100

    async def visitor(batcher: Batcher, number: int) -> None:
        for _ in range(questions // visitors):
            start = time.perf_counter()
            await batcher.predict(rows[number % 64])
            times.append(time.perf_counter() - start)

    async with running(Batcher(HeavyModel(), size, seconds)) as batcher:
        await batcher.predict(rows[0])
        start = time.perf_counter()
        await asyncio.gather(*(visitor(batcher, n) for n in range(visitors)))
        seconds_in_all = time.perf_counter() - start
    return len(times) / seconds_in_all, statistics.median(times) * 1000


async def main() -> None:
    for visitors in (1, 64):
        for size, seconds in ((1, 0), (32, 0.005), (32, 0.05)):
            speed, wait = await visit(visitors, size, seconds)
            print(
                f"{visitors:2} visitors, box of {size:2}, {seconds * 1000:2.0f} ms: "
                f"{speed:6.0f} answers each second, p50 {wait:.1f} ms"
            )


if __name__ == "__main__":
    asyncio.run(main())
