"""Tests for the security log: no secrets in it, and an alarm when it is needed."""

import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, sessionmaker

from app.conftest import act_as
from app.make_librarian import make_librarian
from app.models import Member
from app.request_facts import HideDetail
from app.security_log import ALARMS, FAILED_IN_A_DAY, SecurityLog

SECRET = "a quiet reading room"
ASHA = {"name": "Asha", "email": "asha@example.com", "password": SECRET}


def lines(caplog: pytest.LogCaptureFixture) -> list[str]:
    found = [r for r in caplog.records if r.name == "library.security"]
    return [record.getMessage() for record in found]


def test_a_login_leaves_a_line_without_secrets(
    visitor: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    visitor.post("/members", json=ASHA)
    good = {"email": ASHA["email"], "password": SECRET}
    # She typed the password into the field for the email address.
    for login in (good | {"email": SECRET}, good | {"password": "wrong"}, good):
        visitor.post("/login", json=login)
    assert lines(caplog) == [
        "login_failed member=unknown",
        "login_failed member=1",
        "login_ok member=1",
    ]
    assert SECRET not in caplog.text
    assert ASHA["email"] not in caplog.text


def test_forbidden_things_are_written_down(
    client: TestClient, caplog: pytest.LogCaptureFixture
) -> None:
    act_as(Member(id=7, name="Eve", email="eve@example.com", is_librarian=False))
    client.delete("/books/1")
    client.post("/loans", json={"book_id": 1, "member_id": 1})
    client.post("/logout", headers={"Origin": "https://evil.example"})
    assert lines(caplog) == [
        "not_allowed member=7",
        "not_allowed member=7",
        "foreign_page member=unknown",
    ]


def test_the_alarm_rings_once(caplog: pytest.LogCaptureFixture) -> None:
    now = 0.0
    log = SecurityLog(clock=lambda: now)
    for _ in range(ALARMS["login_failed"] * 3):
        log.note("login_failed")
    assert sum(line.startswith("ALARM") for line in lines(caplog)) == 1
    now = 1_000
    for _ in range(ALARMS["login_failed"] - 1):
        log.note("login_failed")
    assert sum(line.startswith("ALARM") for line in lines(caplog)) == 1
    log.note("login_failed")
    assert sum(line.startswith("ALARM") for line in lines(caplog)) == 2


def test_a_patient_attacker_is_noticed_too(caplog: pytest.LogCaptureFixture) -> None:
    """One try every 20 minutes, or many computers together: never 30 in 5 minutes."""
    now = 0.0
    log = SecurityLog(clock=lambda: now)
    for _ in range(FAILED_IN_A_DAY):
        now += 1_200
        log.note("login_failed", member_id=2)
        log.note("login_failed", member_id=3 if now % 7_200 else 4)
    alarms = [line for line in lines(caplog) if line.startswith("ALARM")]
    assert alarms == ["ALARM: 50 times login_failed for member=2 in a day"]


def test_a_new_librarian_is_written_down_with_a_number(
    visitor: TestClient,
    new_session: sessionmaker[Session],
    caplog: pytest.LogCaptureFixture,
) -> None:
    visitor.post("/members", json=ASHA)
    with new_session() as session:
        make_librarian(session, "asha@example.com")
    assert lines(caplog) == ["became_librarian member=1"]


def test_the_database_does_not_tell_values_to_the_log() -> None:
    try:
        text = "duplicate key\nDETAIL:  Key (email)=(asha@example.com) already exists."
        raise IntegrityError("INSERT INTO members", {}, Exception(text))
    except IntegrityError as error:
        record = logging.LogRecord(
            "uvicorn.error", logging.ERROR, "", 1, "crash", (), None
        )
        record.exc_info = (type(error), error, error.__traceback__)
    HideDetail().filter(record)
    text = logging.Formatter().format(record)
    assert "duplicate key" in text
    assert "INSERT INTO members" in text
    assert "asha@example.com" not in text
