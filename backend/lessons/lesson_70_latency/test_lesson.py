"""These tests check the claims of lesson 70."""

from statistics import mean

import pytest

from lessons.lesson_70_latency.library import PretendServer, ordinary_day
from lessons.lesson_70_latency.step1_works import percentile
from lessons.lesson_70_latency.step2_breaks import polite_test
from lessons.lesson_70_latency.step3_better import describe, honest_test


def test_percentile_takes_a_time_that_somebody_really_had() -> None:
    times = [30.0, 10.0, 20.0, 40.0]
    assert percentile(times, 50) == 20
    assert percentile(times, 75) == 30
    assert percentile(times, 76) == 40
    assert percentile(times, 100) == 40


def test_percentile_refuses_nonsense() -> None:
    with pytest.raises(ValueError, match="no times"):
        percentile([], 50)
    with pytest.raises(ValueError, match="percent"):
        percentile([1.0], 0)


def test_nobody_waits_as_long_as_the_average() -> None:
    times = ordinary_day()
    assert not [one for one in times if abs(one - mean(times)) < 20]


def test_p95_can_look_good_while_p99_is_terrible() -> None:
    times = ordinary_day()
    assert percentile(times, 95) < 26
    assert percentile(times, 99) > 1_500


def test_the_polite_test_does_not_see_the_break() -> None:
    polite = polite_test(PretendServer().answer, visits=500, every=0.020)
    honest = honest_test(PretendServer().answer, visits=500, every=0.020)
    assert sum(one > 0.1 for one in polite) == 1
    assert sum(one > 0.1 for one in honest) > 150
    assert max(polite) == pytest.approx(max(honest), abs=0.02)


def test_describe_never_gives_one_number_alone() -> None:
    assert list(describe([1.0, 2.0])) == ["count", "p50", "p95", "p99", "max"]
