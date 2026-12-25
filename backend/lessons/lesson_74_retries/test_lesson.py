"""These tests check the claims of lesson 74."""

import random

import pytest

from lessons.lesson_74_retries import step1_works
from lessons.lesson_74_retries.library import (
    BusyError,
    NoSuchBookError,
    OtherLibrary,
    WeakServer,
)
from lessons.lesson_74_retries.step2_breaks import find_at_any_price
from lessons.lesson_74_retries.step3_better import politely, waits, within


def test_a_short_trouble_passes() -> None:
    assert step1_works.find(OtherLibrary(failures=2), "Dune") == "Dune: shelf 3"


def test_a_missing_book_is_not_asked_again() -> None:
    careless, polite = OtherLibrary(), OtherLibrary()
    find_at_any_price(careless, "Atlantis")
    with pytest.raises(NoSuchBookError):
        politely(lambda: polite.find("Atlantis"))
    assert (careless.asked, polite.asked) == (5, 1)


def test_there_is_a_last_try() -> None:
    library = OtherLibrary(failures=100)
    slept: list[float] = []
    with pytest.raises(BusyError):
        politely(lambda: library.find("Dune"), tries=4, sleep=slept.append)
    assert (library.asked, len(slept)) == (4, 3)


def test_the_whole_time_has_a_limit() -> None:
    library = OtherLibrary(failures=100)
    with pytest.raises(BusyError):
        politely(lambda: library.find("Dune"), tries=50, in_total=0.2)
    assert library.asked < 20


def test_the_longest_wait_doubles_up_to_a_limit() -> None:
    longest = waits(8, dice=lambda low, high: high)
    assert longest == [0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 5.0]
    assert all(0 <= one <= limit for one, limit in zip(waits(8), longest, strict=True))


def test_a_silent_library_costs_only_the_time_limit() -> None:
    with pytest.raises(TimeoutError):
        within(0.05, lambda: OtherLibrary(seconds=0.3).find("Dune"))


def test_chance_serves_more_visitors() -> None:
    stubborn = [[0.5] * 5 for _ in range(200)]
    dice = random.Random(1)
    polite = [waits(6, first=0.5, dice=dice.uniform) for _ in range(200)]
    assert WeakServer().play(200, stubborn)[1] < 60
    assert WeakServer().play(200, polite)[1] > 120
