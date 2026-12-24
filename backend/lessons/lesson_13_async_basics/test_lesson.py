"""Proves the claims made in lesson 13."""

import asyncio
import inspect
import time

import pytest

from lessons.lesson_13_async_basics import step1_works, step2_breaks, step3_better


def seconds_for(job: object) -> float:
    start = time.perf_counter()
    asyncio.run(job)
    return time.perf_counter() - start


def test_waiting_together_is_faster_than_in_turn() -> None:
    assert seconds_for(step1_works.ask_in_turn()) >= 1.5
    assert seconds_for(step1_works.ask_together()) < 1.2


def test_the_questions_go_out_before_the_first_answer(
    capsys: pytest.CaptureFixture[str],
) -> None:
    asyncio.run(step1_works.ask_together())
    lines = capsys.readouterr().out.splitlines()
    assert all("ask" in line for line in lines[:3])
    assert all("answer" in line for line in lines[3:])


def test_a_call_without_await_gives_a_job_and_no_answer() -> None:
    job = step2_breaks.ask_branch("North")
    assert inspect.iscoroutine(job)
    job.close()


def test_time_sleep_freezes_the_others() -> None:
    async def three() -> None:
        await asyncio.gather(*[step2_breaks.ask_and_freeze("x") for _ in range(3)])

    assert seconds_for(three()) >= 1.5


def test_one_slow_branch_does_not_spoil_the_answer() -> None:
    answers = asyncio.run(step3_better.ask_all(["West", "North"]))
    assert answers == ["West: no answer", "North: 2 copies"]


def test_no_task_is_left_behind() -> None:
    async def ask_and_count() -> int:
        await step3_better.ask_all(["West", "North"], seconds=0.3)
        return len(asyncio.all_tasks())

    # Only the task that is counting is left.
    assert asyncio.run(ask_and_count()) == 1


async def fail() -> None:
    raise ValueError("no such branch")


def test_gather_leaves_the_others_running_after_a_failure() -> None:
    async def check() -> bool:
        other = asyncio.create_task(asyncio.sleep(0.2))
        with pytest.raises(ValueError, match="no such branch"):
            await asyncio.gather(fail(), other)
        return other.done()

    assert asyncio.run(check()) is False


def test_a_group_stops_the_others_after_a_failure() -> None:
    async def check() -> bool:
        with pytest.raises(ExceptionGroup):
            async with asyncio.TaskGroup() as group:
                other = group.create_task(asyncio.sleep(0.2))
                group.create_task(fail())
        return other.cancelled()

    assert asyncio.run(check()) is True
