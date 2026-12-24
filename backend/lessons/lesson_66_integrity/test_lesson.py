"""The attacker's tests. TRY=step1_works runs them against the weak version."""

import importlib
import json
import os

import pytest

from lessons.lesson_66_integrity.library import BOOKS
from lessons.lesson_66_integrity.step1_works import pack as pack_simply
from lessons.lesson_66_integrity.step2_breaks import Evil
from lessons.lesson_66_integrity.step3_better import BadParcelError, make_seal

step = os.environ.get("TRY", "step3_better")
module = importlib.import_module(f"lessons.lesson_66_integrity.{step}")


def test_an_honest_parcel_arrives() -> None:
    assert module.unpack(*module.pack(BOOKS)) == BOOKS


def test_a_stranger_cannot_make_a_parcel() -> None:
    with pytest.raises(Exception, match="seal"):
        module.unpack(*pack_simply([{"title": "Dune", "copies": 9}]))


def test_code_in_a_parcel_never_runs(capsys: pytest.CaptureFixture[str]) -> None:
    parcel, control = pack_simply([Evil()])
    for seal in (control, make_seal(parcel)):  # even if the partner itself is evil
        with pytest.raises((BadParcelError, ValueError)):
            module.unpack(parcel, seal)
    assert "stranger" not in capsys.readouterr().out


def test_a_damaged_parcel_is_noticed() -> None:
    parcel, seal = module.pack(BOOKS)
    with pytest.raises(Exception, match=r"seal|damaged"):
        module.unpack(parcel + b" ", seal)


@pytest.mark.parametrize("copies", [0, -1, 2_000_000, "many"])
def test_a_good_seal_does_not_make_nonsense_true(copies: object) -> None:
    parcel = json.dumps([{"title": "Dune", "copies": copies}]).encode()
    with pytest.raises(ValueError):
        module.unpack(parcel, make_seal(parcel))
