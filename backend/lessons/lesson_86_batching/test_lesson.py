"""These tests check the claims of lesson 86."""

import asyncio

import numpy as np
import pytest

from lessons.lesson_86_batching.library import HeavyModel, make_rows
from lessons.lesson_86_batching.step1_works import compare
from lessons.lesson_86_batching.step2_breaks import forty_visitors
from lessons.lesson_86_batching.step3_better import (
    Batcher,
    TooManyWaitingError,
    running,
)


def test_together_gives_the_same_answers() -> None:
    compare(16, HeavyModel())


def test_the_last_eight_wait_for_ever() -> None:
    assert asyncio.run(forty_visitors()) == (32, 8)


def test_nobody_waits_for_ever_and_everybody_gets_their_own_answer() -> None:
    async def check() -> None:
        model, rows = HeavyModel(), make_rows(40)
        async with running(Batcher(model)) as batcher:
            answers = await asyncio.gather(*map(batcher.predict, rows))
        assert model.runs <= 5
        assert np.allclose(answers, model.predict(rows), atol=1e-4)

    asyncio.run(check())


def test_one_bad_box_does_not_stop_the_worker() -> None:
    async def check() -> None:
        rows = make_rows(1)
        async with running(Batcher(HeavyModel())) as batcher:
            with pytest.raises(ValueError):
                await batcher.predict(np.zeros(3, dtype=np.float32))
            assert isinstance(await batcher.predict(rows[0]), float)

    asyncio.run(check())


def test_too_many_are_refused_at_once() -> None:
    async def check() -> None:
        batcher = Batcher(HeavyModel(), most_waiting=1)  # and nobody works
        first = asyncio.create_task(batcher.predict(make_rows(1)[0]))
        await asyncio.sleep(0)
        with pytest.raises(TooManyWaitingError):
            await batcher.predict(make_rows(1)[0])
        first.cancel()

    asyncio.run(check())
