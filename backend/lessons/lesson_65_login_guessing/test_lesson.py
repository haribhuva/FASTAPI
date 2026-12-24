"""The attacker's tests. TRY=simple or TRY=lock runs them against a weak version."""

import os

import pytest

from lessons.lesson_65_login_guessing import step1_works, step2_breaks
from lessons.lesson_65_login_guessing.library import COMMON, LogIn
from lessons.lesson_65_login_guessing.step2_breaks import guess
from lessons.lesson_65_login_guessing.step3_better import Guard, is_too_easy

BEN = ("ben@example.com", "a quiet reading room", "10.0.0.1")


@pytest.fixture
def log_in() -> LogIn:
    step2_breaks.wrong.clear()
    versions = {
        "simple": step1_works.log_in,
        "lock": step2_breaks.log_in_with_lock,
        "guard": Guard().log_in,
    }
    return versions[os.environ.get("TRY", "guard")]


def test_a_list_of_common_passwords_does_not_help(log_in: LogIn) -> None:
    assert guess(log_in, "asha@example.com") is None


def test_an_attacker_cannot_lock_out_the_owner(log_in: LogIn) -> None:
    for second in range(1_000):
        log_in("ben@example.com", "wrong", "6.6.6.6", second)
    assert log_in(*BEN, 1_000) == "welcome"


def test_many_accounts_from_one_address(log_in: LogIn) -> None:
    """One password, tried with 100 accounts: each account sees only one try."""
    answers = [log_in(f"{n}@example.com", COMMON[0], "6.6.6.6", 0) for n in range(100)]
    assert answers.count("wrong") == 20


def test_a_good_login_does_not_wash_the_attacker_clean(log_in: LogIn) -> None:
    """Eve logs in to an account of her own after each few guesses."""
    tried = 0
    for n in range(100):
        tried += log_in(f"{n}@example.com", "wrong", "6.6.6.6", 0) == "wrong"
        if n % 4 == 0:
            log_in(BEN[0], BEN[1], "6.6.6.6", 0)
    assert tried == 20


def test_an_honest_mistake_is_forgiven(log_in: LogIn) -> None:
    for _ in range(3):
        for _ in range(4):
            assert log_in(BEN[0], "wrong", BEN[2], 0) == "wrong"
        assert log_in(*BEN, 0) == "welcome"


@pytest.mark.parametrize(
    ("password", "easy"),
    [
        ("passwordpassword", True),
        ("Asha-Library-2026", True),
        ("aaaaaaaaaaaaaaaaaaaa", True),
        ("abcabcabcabcabcabc", True),
        ("sunshinesunshine", True),
        ("a quiet reading room", False),
        ("seven otters read novels", False),
    ],
)
def test_easy_passwords(password: str, easy: bool) -> None:
    assert is_too_easy(password, "asha@example.com") is easy
