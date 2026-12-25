"""These tests check the claims of lesson 78. They need no Docker."""

from lessons.lesson_78_docker.library import BACKEND, CARELESS, GOOD, instructions
from lessons.lesson_78_docker.step1_works import runs_again
from lessons.lesson_78_docker.step3_better import problems


def test_the_careless_recipe_has_six_mistakes() -> None:
    assert len(problems(CARELESS)) == 6


def test_the_recipe_of_the_app_has_none() -> None:
    assert problems(GOOD) == []


def test_a_change_of_the_code_installs_nothing() -> None:
    again = runs_again(instructions(GOOD), "app/books.py")
    assert again
    assert not [line for line in again if "uv sync" in line]
    assert "RUN uv sync --locked --no-dev" in runs_again(instructions(GOOD), "uv.lock")


def test_everything_that_the_recipe_copies_exists() -> None:
    allowed = (BACKEND / ".dockerignore").read_text().splitlines()
    for word, rest in instructions(GOOD):
        if word == "COPY" and "--from=" not in rest:
            for source in rest.split()[:-1]:
                assert (BACKEND / source).exists(), source
                assert f"!{source}" in allowed, source


def test_secrets_stay_outside() -> None:
    lines = (BACKEND / ".dockerignore").read_text().splitlines()
    rules = [line for line in lines if line and not line.startswith("#")]
    assert rules[0] == "*"
    assert "!.env" not in rules
