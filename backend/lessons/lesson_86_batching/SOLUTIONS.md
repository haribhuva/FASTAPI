# Lesson 86: Solutions

## Easy

1. Yes. This is the case it was made for.
2. No. Everybody would only wait.
3. Yes, but without waiting: you have the whole list. Calculate 32 at a time.
4. No. The provider does it for you.

## Medium

`my_counting.py`:

```python
from lessons.lesson_86_batching.step3_better import Batcher, Waiting


class CountingBatcher(Batcher):
    sizes: list[int]

    async def collect(self) -> list[Waiting]:
        box = await super().collect()
        self.sizes = [*getattr(self, "sizes", []), len(box)]
        return box
```

## Hard

`my_patient.py`:

```python
import asyncio

import numpy as np

from lessons.lesson_86_batching.step3_better import Batcher


async def ask(batcher: Batcher, row: np.ndarray, patience: float) -> float | None:
    try:
        async with asyncio.timeout(patience):
            return await batcher.predict(row)
    except TimeoutError:
        return None
```

`test_my_batching.py`:

```python
import asyncio

from lessons.lesson_86_batching.library import HeavyModel, make_rows
from lessons.lesson_86_batching.my_counting import CountingBatcher
from lessons.lesson_86_batching.my_patient import ask
from lessons.lesson_86_batching.step3_better import Batcher, running


def test_the_sizes_of_the_boxes() -> None:
    async def check() -> list[int]:
        rows = make_rows(11)
        async with running(CountingBatcher(HeavyModel(), seconds=0.05)) as batcher:
            await asyncio.gather(*map(batcher.predict, rows[:10]))
            await batcher.predict(rows[10])
        return batcher.sizes

    assert asyncio.run(check()) == [10, 1]


def test_nobody_calculates_for_somebody_who_has_left() -> None:
    async def check() -> int:
        model = HeavyModel()
        async with running(Batcher(model, seconds=0.2)) as batcher:
            assert await ask(batcher, make_rows(1)[0], patience=0.01) is None
            await asyncio.sleep(0.4)
        return model.runs

    assert asyncio.run(check()) == 0
```

When the time is over, `asyncio.timeout` cancels the waiting, and with it the future. So `answer.done()` is true, and `work` leaves this visitor out.

## Quiz

1. The large table must come from the memory only once.
2. If too few come, the last ones wait for ever.
3. With the first visitor in it.
4. The box waited 5 ms for others, and nobody came.
5. Otherwise it grows until the memory is full, and everybody waits too long. A quick "no" is better.
