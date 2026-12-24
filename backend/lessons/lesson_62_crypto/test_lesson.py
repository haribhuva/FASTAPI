"""The attacker's tests. TRY=step2_breaks runs them against the weak version."""

import importlib
import os

import pytest
from cryptography.fernet import Fernet, InvalidToken

from lessons.lesson_62_crypto import step2_breaks, step3_better

step = os.environ.get("TRY", "step3_better")
box = importlib.import_module(f"lessons.lesson_62_crypto.{step}")
PHONE = "phone: +91 98765 43210"


def test_what_was_hidden_can_be_shown() -> None:
    assert box.reveal(box.protect(PHONE)) == PHONE


def test_equal_texts_look_different() -> None:
    assert box.protect(PHONE) != box.protect(PHONE)


@pytest.mark.parametrize("place", [5, 20, -5])
def test_a_changed_letter_is_noticed(place: int) -> None:
    hidden = list(box.protect(PHONE))
    hidden[place] = "A" if hidden[place] != "A" else "B"
    with pytest.raises(InvalidToken):
        box.reveal("".join(hidden))


def test_the_home_made_key_is_calculated() -> None:
    hidden = step2_breaks.protect(PHONE)
    assert step2_breaks.find_key(hidden, "phone: ") == b"tigerti"


def test_codes_from_random_can_be_guessed() -> None:
    assert step2_breaks.make_code(1_000) in step2_breaks.guess_code(1_020)
    assert len({step3_better.make_code() for _ in range(100)}) > 90


def test_a_key_can_be_changed() -> None:
    old = Fernet(step3_better.OLD_KEY).encrypt(b"secret").decode()
    fresh = step3_better.change_key(old)
    assert step3_better.reveal(fresh) == "secret"
    with pytest.raises(InvalidToken):
        Fernet(step3_better.OLD_KEY).decrypt(fresh)
