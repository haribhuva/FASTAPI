"""Step 2: wait until the box is full. DO NOT USE IN PRODUCTION."""

import asyncio

import numpy as np

from lessons.lesson_86_batching.library import HeavyModel, make_rows


class WaitsForAFullBox:
    def __init__(self, model: HeavyModel, size: int = 32) -> None:
        self.model = model
        self.size = size
        self.waiting: list[tuple[np.ndarray, asyncio.Future[float]]] = []

    async def predict(self, row: np.ndarray) -> float:
        answer: asyncio.Future[float] = asyncio.get_running_loop().create_future()
        self.waiting.append((row, answer))
        if len(self.waiting) == self.size:
            box, self.waiting = self.waiting, []
            results = self.model.predict(np.stack([row for row, _ in box]))
            for (_, one), result in zip(box, results, strict=True):
                one.set_result(float(result))
        return await answer


async def forty_visitors() -> tuple[int, int]:
    """How many get an answer, and how many wait for somebody who never comes?"""
    batcher = WaitsForAFullBox(HeavyModel())
    tasks = [asyncio.create_task(batcher.predict(row)) for row in make_rows(40)]
    done, waiting = await asyncio.wait(tasks, timeout=1)
    for task in waiting:
        task.cancel()
    return len(done), len(waiting)


if __name__ == "__main__":
    done, waiting = asyncio.run(forty_visitors())
    print(f"after one second: {done} have an answer, {waiting} are still waiting")
