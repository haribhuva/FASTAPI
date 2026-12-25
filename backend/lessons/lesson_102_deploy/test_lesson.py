"""These tests check the claims of lesson 102. They need no Docker and no server."""

import re
from pathlib import Path

import pytest

from deploy import check_server
from deploy.check_server import Server, check, show
from lessons.lesson_102_deploy import step1_works, step2_breaks, step3_better
from lessons.lesson_102_deploy.library import (
    AT_HOME,
    BACKEND,
    CAREFUL,
    front_door,
    running_app,
)


def problems(results: dict[str, str | None]) -> set[str]:
    return {name for name, problem in results.items() if problem}


def test_the_simple_check_is_happy_with_a_careless_server(tmp_path: Path) -> None:
    with running_app(tmp_path, AT_HOME):
        assert step1_works.is_it_there()


def test_a_stranger_finds_the_problems(tmp_path: Path) -> None:
    results = step2_breaks.look_at_careless_server(tmp_path)
    assert {"http leads to https", "inner doors are closed"} <= problems(results)
    assert show(results) == 1


def test_a_front_door_alone_is_not_enough(tmp_path: Path) -> None:
    results = step3_better.look_at_server(tmp_path, AT_HOME)
    assert problems(results) == {"the headers are there", "private pages are hidden"}


def test_the_careful_server_is_fine(tmp_path: Path) -> None:
    results = step3_better.look_at_server(tmp_path, CAREFUL)
    assert problems(results) == set()
    assert show(results) == 0


def test_an_unknown_certificate_is_a_problem(tmp_path: Path) -> None:
    with running_app(tmp_path, CAREFUL), front_door(tmp_path) as server:
        server.trust = None
        assert "the certificate is good" in problems(check(server))


def test_all_doors_of_compose_are_in_the_check() -> None:
    """Whoever opens a new door must think about it."""
    text = (BACKEND / "compose.yaml").read_text()
    # "127.0.0.1:5433:5432": 5433 outside of the box, 5432 inside.
    doors = {int(one) for pair in re.findall(r":(\d+):(\d+)\"", text) for one in pair}
    assert doors <= set(check_server.INSIDE_ONLY)


def test_nobody_there_is_a_problem_and_no_crash() -> None:
    server = Server("localhost", 1, 1, "127.0.0.1", secret_doors={})
    assert len(problems(check(server))) == 5


@pytest.mark.parametrize("name", ["compose.yaml", "compose.internet.yaml"])
def test_the_guide_names_files_that_exist(name: str) -> None:
    assert name in (BACKEND / "docs" / "DEPLOY.md").read_text()
    assert (BACKEND / name).exists()
