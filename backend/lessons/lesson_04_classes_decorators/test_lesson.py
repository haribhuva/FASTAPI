"""Proves the claims made in lesson 4."""

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

import pytest
from fastapi import FastAPI

from lessons.lesson_04_classes_decorators import step1_works, step3_better


def test_the_broken_version_leaks_data_and_loses_the_fee() -> None:
    result = subprocess.run(
        [sys.executable, str(Path(__file__).parent / "step2_breaks.py")],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "Ravi has: ['Private medical guide']" in result.stdout
    assert "Fee: None" in result.stdout
    assert "name is now: wrapper" in result.stdout


@pytest.mark.parametrize("member_class", [step1_works.Member, step3_better.Member])
def test_each_member_owns_their_list(member_class: type) -> None:
    asha = member_class("Asha")
    ravi = member_class("Ravi")
    asha.borrow("Dune")
    assert asha.borrowed == ["Dune"]
    assert ravi.borrowed == []


def test_a_dataclass_refuses_a_shared_list() -> None:
    with pytest.raises(ValueError, match="default_factory"):

        @dataclass
        class Unsafe:
            borrowed: list[str] = []


def test_the_decorator_keeps_the_answer_and_the_name(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert step3_better.late_fee(3) == 15
    assert step3_better.late_fee.__name__ == "late_fee"
    assert capsys.readouterr().out == "Using late_fee\n"


def test_the_decorator_accepts_values_given_by_name() -> None:
    label = step3_better.book_label("Emma", author="Jane Austen")
    assert label == "Emma by Jane Austen"


def test_the_at_sign_is_only_a_shorter_way_to_write_a_call() -> None:
    def double(value: int) -> int:
        return 2 * value

    assert step1_works.announce(double)(4) == 8


def test_fastapi_records_the_function_and_hands_it_back() -> None:
    app = FastAPI()

    def list_books() -> list[str]:
        return ["Dune"]

    assert app.get("/books")(list_books) is list_books
    assert "/books" in app.openapi()["paths"]
