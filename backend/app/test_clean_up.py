"""Tests for the clean-up: old things go, and everything else stays."""

from datetime import UTC, datetime, timedelta
from threading import Event

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app import worker
from app.clean_up import clean_up
from app.models import AiSpending, LendingKey, LoginSession, Member

NOW = datetime(2026, 5, 4, 12, tzinfo=UTC)


def test_only_old_things_go(new_session: sessionmaker[Session]) -> None:
    with new_session.begin() as db:
        db.add(Member(id=1, name="Asha", email="asha@example.com"))
        db.flush()
        for name, days in (("old", 8), ("young", 6)):
            made = NOW - timedelta(days=days)
            db.add(LendingKey(key=name, book_id=1, member_id=1, created_at=made))
        for name, hours in (("old", 0), ("young", 1)):
            ends = NOW + timedelta(hours=hours)
            db.add(LoginSession(fingerprint=name, member_id=1, ends_at=ends))
        for days in (91, 89):
            day = (NOW - timedelta(days=days)).date()
            db.add(AiSpending(day=day, member_id=0, millionths=1))

    gone = clean_up(new_session, NOW)

    assert gone == {"lending keys": 1, "logins": 1, "spending": 1}
    with new_session() as db:
        assert db.scalars(select(LendingKey.key)).all() == ["young"]
        assert db.scalars(select(LoginSession.fingerprint)).all() == ["young"]
        assert len(db.scalars(select(AiSpending.day)).all()) == 1
        assert db.get(Member, 1) is not None
    assert set(clean_up(new_session, NOW).values()) == {0}


def test_the_worker_cleans_once_an_hour(
    new_session: sessionmaker[Session], monkeypatch: pytest.MonkeyPatch
) -> None:
    cleaned, rounds = [], []
    clock = iter([0.0, 10.0, 3599.0, 3600.0, 3700.0])
    stop = Event()

    def one_round(_: object) -> bool:
        rounds.append(1)
        if len(rounds) == 5:
            stop.set()
        return True

    monkeypatch.setattr(worker, "work_once", one_round)
    monkeypatch.setattr(worker, "clean_up", lambda *_: cleaned.append(len(rounds)))
    monkeypatch.setattr(worker, "monotonic", lambda: next(clock))
    worker.work(new_session, stop)
    assert cleaned == [0, 3]
