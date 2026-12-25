"""Tests for the breaker."""

from app.breaker import Breaker


class Clock:
    now = 100.0

    def __call__(self) -> float:
        return self.now


def test_a_few_failures_do_not_matter() -> None:
    breaker = Breaker(failures=3)
    assert not breaker.failed()
    assert not breaker.failed()
    breaker.worked()
    assert not breaker.failed()
    assert breaker.may_ask()


def test_after_a_rest_only_one_may_try() -> None:
    clock = Clock()
    breaker = Breaker(failures=3, rest=10, clock=clock)
    assert [breaker.failed() for _ in range(3)] == [False, False, True]
    assert not breaker.may_ask()
    clock.now += 10
    assert [breaker.may_ask() for _ in range(3)] == [True, False, False]
    assert not breaker.failed()  # it is known already, so there is no second alarm
    assert not breaker.may_ask()
    clock.now += 10
    assert breaker.may_ask()
    breaker.worked()
    assert [breaker.may_ask() for _ in range(3)] == [True, True, True]
