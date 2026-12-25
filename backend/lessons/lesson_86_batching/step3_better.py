"""Step 3: wait for others, but only a moment. And never with too many."""

import asyncio
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

import numpy as np

from lessons.lesson_86_batching.library import HeavyModel, make_rows


class TooManyWaitingError(Exception):
    """Better an honest no than a very late answer. In an app: 503."""


Waiting = tuple[np.ndarray, asyncio.Future[float]]


class Batcher:
    """Collects what comes within a few milliseconds, and calculates it together."""

    def __init__(
        self,
        model: HeavyModel,
        size: int = 32,
        seconds: float = 0.005,
        most_waiting: int = 500,
    ) -> None:
        self.model = model
        self.size = size
        self.seconds = seconds
        self.queue: asyncio.Queue[Waiting] = asyncio.Queue(most_waiting)

    async def predict(self, row: np.ndarray) -> float:
        answer: asyncio.Future[float] = asyncio.get_running_loop().create_future()
        try:
            self.queue.put_nowait((row, answer))
        except asyncio.QueueFull:
            raise TooManyWaitingError from None
        return await answer

    async def collect(self) -> list[Waiting]:
        """The first one may take its time. For all others, we wait only a moment."""
        box = [await self.queue.get()]
        try:
            async with asyncio.timeout(self.seconds):
                while len(box) < self.size:
                    box.append(await self.queue.get())
        except TimeoutError:
            pass
        return box

    async def work(self) -> None:
        while True:
            box = await self.collect()
            # Whoever has left meanwhile needs no answer.
            box = [(row, answer) for row, answer in box if not answer.done()]
            if not box:
                continue
            rows = np.stack([row for row, _ in box])
            try:
                # In a thread, so that the event loop can collect the next ones.
                results = await asyncio.to_thread(self.model.predict, rows)
            except Exception as error:
                # One bad box must not stop the worker for all others.
                for _, answer in box:
                    if not answer.done():
                        answer.set_exception(error)
                continue
            for (_, answer), result in zip(box, results, strict=True):
                if not answer.done():
                    answer.set_result(float(result))


@asynccontextmanager
async def running(batcher: Batcher) -> AsyncIterator[Batcher]:
    """In an app, this belongs into the lifespan."""
    worker = asyncio.create_task(batcher.work())
    try:
        yield batcher
    finally:
        worker.cancel()


async def main() -> None:
    model = HeavyModel()
    async with running(Batcher(model)) as batcher:
        answers = await asyncio.gather(*map(batcher.predict, make_rows(40)))
    print(f"{len(answers)} answers, and the model ran only {model.runs} times")


if __name__ == "__main__":
    asyncio.run(main())
