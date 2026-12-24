"""These tests check the claims of lesson 55."""

import time
from collections.abc import Iterator
from datetime import timedelta
from threading import Thread

import pytest
from sqlalchemy import Engine, event, func, select
from sqlalchemy.orm import Session

from lessons.lesson_55_refresh.library import (
    ACCESS_TIME,
    Base,
    RefreshToken,
    in_memory,
    make_access_token,
    now,
    who,
)
from lessons.lesson_55_refresh.step1_works import log_in, refresh_simply
from lessons.lesson_55_refresh.step3_better import PleaseLogInError, refresh


@pytest.fixture
def session() -> Iterator[Session]:
    with Session(in_memory()) as session:
        yield session


def test_an_access_token_ends_soon() -> None:
    assert who(make_access_token(1, now())) == 1
    assert who(make_access_token(1, now() - ACCESS_TIME - timedelta(seconds=1))) is None


def test_a_simple_ticket_works_again_and_again(session: Session) -> None:
    _, ticket = log_in(session, 1)
    assert [who(refresh_simply(session, ticket)) for _ in range(3)] == [1, 1, 1]


def test_a_ticket_works_once_and_a_second_use_ends_the_family(
    session: Session,
) -> None:
    _, first = log_in(session, 1)
    access, second = refresh(session, first)
    assert who(access) == 1
    with pytest.raises(PleaseLogInError):
        refresh(session, first)
    with pytest.raises(PleaseLogInError):
        refresh(session, second)


def test_a_quick_thief_cannot_save_a_ticket(postgres: Engine) -> None:
    """The thief refreshes in the same moment in which Asha shows the old ticket."""
    Base.metadata.create_all(postgres)
    with Session(postgres) as asha, Session(postgres) as thief:
        _, first = log_in(asha, 1)
        _, second = refresh(asha, first)
        new: list[str] = []

        def finish_later(_: Session) -> None:
            time.sleep(0.3)

        event.listen(thief, "before_commit", finish_later)
        worker = Thread(target=lambda: new.append(refresh(thief, second)[1]))
        worker.start()
        time.sleep(0.1)
        with pytest.raises(PleaseLogInError):
            refresh(asha, first)
        worker.join()
        with pytest.raises(PleaseLogInError):
            refresh(asha, new[0])


def test_another_device_is_not_disturbed(session: Session) -> None:
    _, laptop = log_in(session, 1)
    _, telephone = log_in(session, 1)
    refresh(session, laptop)
    with pytest.raises(PleaseLogInError):
        refresh(session, laptop)
    assert refresh(session, telephone)


def test_an_old_or_unknown_ticket_is_refused(session: Session) -> None:
    _, ticket = log_in(session, 1)
    with pytest.raises(PleaseLogInError):
        refresh(session, ticket, at=now() + timedelta(days=31))
    with pytest.raises(PleaseLogInError):
        refresh(session, "invented")


def test_no_ticket_is_kept_readable(session: Session) -> None:
    _, ticket = log_in(session, 1)
    assert session.scalars(select(RefreshToken.fingerprint)).one() != ticket
    assert session.scalar(select(func.count()).select_from(RefreshToken)) == 1
