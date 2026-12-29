"""No job is lost, and no job is done by two workers at the same time."""

import os
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from threading import Event

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from app import jobs
from app.jobs import BORROWED, MOST_TRIES, add_job, borrow_job, work_once
from app.models import Job, JobFacts
from app.worker import work

Factory = sessionmaker[Session]
SOON = timedelta(hours=1)


def waiting(new_session: Factory) -> list[Job]:
    with new_session() as db:
        return list(db.scalars(select(Job).order_by(Job.id)))


def add_letters(new_session: Factory, count: int) -> None:
    with new_session() as db:
        for number in range(count):
            add_job(db, "test", {"book_id": number})
        db.commit()


def do_instead(
    monkeypatch: pytest.MonkeyPatch, work: Callable[[JobFacts], None]
) -> None:
    monkeypatch.setitem(jobs.KINDS, "test", lambda db, facts: work(facts))


def test_a_loan_writes_down_one_letter(
    client: TestClient, new_session: Factory, caplog: pytest.LogCaptureFixture
) -> None:
    person = {
        "name": "Asha",
        "email": "asha@example.com",
        "password": "a quiet reading room",
    }
    client.post("/members", json=person)
    loan = {"book_id": 1, "member_id": 1}
    for _ in range(2):  # the second one is only a repetition
        answer = client.post("/loans", json=loan, headers={"Idempotency-Key": "a" * 8})
        assert answer.status_code == 201
    assert client.post("/loans", json=loan).status_code == 409
    [job] = waiting(new_session)
    assert job.facts == {
        "member_id": 1,
        "book_id": 1,
        "due_on": answer.json()["due_on"],
    }
    assert work_once(new_session)
    assert "letter for member=1" in caplog.text
    assert "asha" not in caplog.text
    assert waiting(new_session) == []
    assert not work_once(new_session)


def test_a_job_that_fails_comes_again_later(
    new_session: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    def fail(facts: JobFacts) -> None:
        raise ConnectionError

    do_instead(monkeypatch, fail)
    add_letters(new_session, 1)
    now = datetime.now(UTC)
    for tries in range(1, MOST_TRIES + 1):
        assert work_once(new_session, now)
        assert not work_once(new_session, now)  # not again at once
        assert waiting(new_session)[0].tries == tries
        now += SOON
    # Given up. But it is still there, so that somebody can look at it.
    assert not work_once(new_session, now)
    assert len(waiting(new_session)) == 1


def test_the_reason_is_logged_even_if_the_job_is_gone(
    new_session: Factory,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
) -> None:
    def ask_and_fail(db: Session, facts: JobFacts) -> None:
        db.scalar(select(Job.id))
        db.rollback()
        with new_session() as other:  # somebody else has finished it meanwhile
            other.execute(delete(Job))
            other.commit()
        db.scalar(select(Job.id))
        raise ConnectionError

    monkeypatch.setitem(jobs.KINDS, "test", ask_and_fail)
    add_letters(new_session, 1)
    assert work_once(new_session)
    assert "job 1: try 1: ConnectionError" in caplog.text


def test_an_unknown_job_does_not_stop_the_worker(new_session: Factory) -> None:
    with new_session() as db:
        add_job(db, "from the future", {})
        db.commit()
    assert work_once(new_session)
    assert waiting(new_session)[0].tries == 1


def test_the_job_of_a_dead_worker_comes_back(new_session: Factory) -> None:
    add_letters(new_session, 1)
    now = datetime.now(UTC)
    with new_session() as db:
        assert borrow_job(db, now) is not None  # and then this worker dies
        assert borrow_job(db, now) is None
        again = borrow_job(db, now + BORROWED)
        assert again is not None
        assert again.tries == 2


def test_a_worker_that_was_too_slow_does_not_delete_the_job_of_another(
    new_session: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    add_letters(new_session, 1)
    now = datetime.now(UTC)

    def slow(facts: JobFacts) -> None:
        with new_session() as other:
            assert borrow_job(other, now + BORROWED) is not None

    do_instead(monkeypatch, slow)
    work_once(new_session, now)
    assert waiting(new_session)[0].tries == 2


@pytest.mark.skipif(os.environ.get("TEST_ON") != "postgres", reason="needs PostgreSQL")
def test_many_workers_never_share_a_job(
    new_session: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    done: list[int] = []
    do_instead(monkeypatch, lambda facts: done.append(facts["book_id"]))
    add_letters(new_session, 60)

    def worker(_: int) -> None:
        while work_once(new_session):
            pass

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(worker, range(4)))
    assert sorted(done) == list(range(60))


def test_the_worker_finishes_its_job_and_stops(
    new_session: Factory, monkeypatch: pytest.MonkeyPatch
) -> None:
    stop = Event()
    do_instead(monkeypatch, lambda facts: stop.set())
    add_letters(new_session, 2)
    work(new_session, stop)
    assert [job.facts for job in waiting(new_session)] == [{"book_id": 1}]
