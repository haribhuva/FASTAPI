"""These tests check the claims of lesson 75."""

import signal

from app.breaker import Breaker
from lessons.lesson_75_breaker import step1_works, step3_better
from lessons.lesson_75_breaker.library import RunningApp, SilentHelper


def test_with_only_a_time_limit_everybody_waits() -> None:
    helper = SilentHelper()
    assert {step1_works.recommend(helper) for _ in range(8)} == {"our own list"}
    assert helper.asked == 8


def test_after_five_failures_nobody_asks() -> None:
    helper, breaker = SilentHelper(), Breaker(failures=5, rest=60)
    for _ in range(100):
        assert step3_better.recommend(helper, breaker) == "our own list"
    assert helper.asked == 5


def test_a_helper_that_is_well_again_is_used_again() -> None:
    helper, breaker = SilentHelper(), Breaker(failures=1, rest=0)
    step3_better.recommend(helper, breaker)
    helper.well = True
    assert step3_better.recommend(helper, breaker) == "here is your answer"


def test_a_kill_cuts_the_visit() -> None:
    answer, _ = RunningApp("step1_works", 8778).stop_during_a_visit(signal.SIGKILL)
    assert answer != "200"


def test_a_polite_stop_finishes_the_visit() -> None:
    app = RunningApp("step1_works", 8779)
    answer, needed = app.stop_during_a_visit(signal.SIGTERM)
    assert answer == "200"
    assert 0.4 < needed < 5
    assert app.ask("/") == "ConnectionRefusedError"
