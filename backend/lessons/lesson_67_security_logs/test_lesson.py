"""Tests for the log. TRY=step1_works runs them against the weak version."""

import logging
import os

import pytest

from lessons.lesson_67_security_logs import step1_works, step3_better
from lessons.lesson_67_security_logs.library import SECRET, visits
from lessons.lesson_67_security_logs.step3_better import Bell, SecurityLog


@pytest.fixture
def lines(caplog: pytest.LogCaptureFixture) -> list[logging.LogRecord]:
    """The log after the whole attack."""
    caplog.set_level(logging.INFO)
    log = SecurityLog()
    for attempt in visits():
        if os.environ.get("TRY") == "step1_works":
            step1_works.log_in(attempt)
        else:
            step3_better.log_in(log, attempt)
    return caplog.records


def test_no_password_is_in_the_log(lines: list[logging.LogRecord]) -> None:
    everything = "\n".join(line.getMessage() for line in lines)
    assert SECRET not in everything
    assert "guess number" not in everything


def test_the_attack_rings_a_bell(lines: list[logging.LogRecord]) -> None:
    alarms = [line for line in lines if line.levelno == logging.CRITICAL]
    assert 1 <= len(alarms) <= 3


def test_we_can_see_who_was_attacked(lines: list[logging.LogRecord]) -> None:
    failed = [one for one in lines if one.getMessage() == "login_failed member=2"]
    assert len(failed) == 40


def test_a_few_mistakes_ring_no_bell() -> None:
    bell = Bell(count=3, seconds=60)
    assert [bell.rings(now) for now in (0, 100, 200, 300)] == [False] * 4


def test_a_bell_rings_once_and_later_again() -> None:
    bell = Bell(count=3, seconds=60)
    assert [bell.rings(now) for now in range(6)] == [False, False, True, *[False] * 3]
    assert [bell.rings(now) for now in range(62, 66)] == [True, False, False, False]
