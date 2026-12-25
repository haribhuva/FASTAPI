"""These tests check the claims of lesson 83."""

from collections.abc import Iterator

import pytest

from app import jobs
from app.practice_database import NoPostgresError
from lessons.lesson_83_queues.library import (
    Factory,
    LetterBox,
    practice_jobs,
    work_until_empty,
)
from lessons.lesson_83_queues.measure import compare_calls
from lessons.lesson_83_queues.step1_works import simple_work_once


@pytest.fixture
def twenty_jobs() -> Iterator[Factory]:
    try:
        with practice_jobs(20) as new_session:
            yield new_session
    except NoPostgresError as error:
        pytest.skip(str(error))


def test_one_simple_worker_is_fine(twenty_jobs: Factory) -> None:
    box = LetterBox()
    work_until_empty(lambda: simple_work_once(twenty_jobs, box), workers=1)
    assert box.report() == "20 letters, 0 members got more than one"


@pytest.mark.filterwarnings("ignore:DELETE statement")
def test_two_simple_workers_send_letters_twice(twenty_jobs: Factory) -> None:
    box = LetterBox()
    work_until_empty(lambda: simple_work_once(twenty_jobs, box), workers=2)
    assert box.letters.total() > 20


def test_our_workers_share_the_jobs(
    twenty_jobs: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    box = LetterBox()
    monkeypatch.setitem(jobs.KINDS, "letter", box.send)
    work_until_empty(lambda: jobs.work_once(twenty_jobs), workers=4)
    assert box.report() == "20 letters, 0 members got more than one"


def test_the_network_is_much_slower_than_a_function() -> None:
    function, network = compare_calls()
    assert network > 100 * function
