"""Proves the claims made in lesson 18."""

import subprocess
import sys
from datetime import date
from pathlib import Path

import pytest
from fastapi.exceptions import DependencyScopeError
from fastapi.testclient import TestClient

from lessons.lesson_18_structure import step1_works, step3_better

BACKEND = Path(__file__).parents[2]


def run_import(name: str) -> subprocess.CompletedProcess[str]:
    code = f"import lessons.lesson_18_structure.{name}"
    return subprocess.run(
        [sys.executable, "-c", code],
        cwd=BACKEND,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_each_router_adds_its_prefix_and_its_heading() -> None:
    client = TestClient(step1_works.app)
    assert client.get("/books").json() == ["Dune", "Emma"]
    assert client.get("/members/3").json() == {"member": 3}
    guide = client.get("/openapi.json").json()
    assert guide["paths"]["/members/{member_id}"]["get"]["tags"] == ["members"]


def test_a_circle_of_imports_cannot_start() -> None:
    result = run_import("circle.main")
    assert result.returncode == 1
    assert "cannot import name 'app' from partially initialized module" in result.stderr


@pytest.mark.parametrize(
    ("name", "opened"), [("step2_breaks", True), ("step3_better", False)]
)
def test_only_the_broken_version_works_while_it_is_read(
    name: str, opened: bool
) -> None:
    assert ("opening the catalogue" in run_import(name).stdout) is opened


def test_the_catalogue_opens_once_and_closes_once(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with TestClient(step3_better.app) as client:
        assert client.get("/books/1").json() == {"title": "Dune"}
        assert client.get("/books/2").json() == {"title": "Emma"}
        assert "closed" not in capsys.readouterr().out.replace("opening", "")
    assert capsys.readouterr().out == "the catalogue is closed\n"


def test_without_with_the_app_never_starts() -> None:
    with pytest.raises(DependencyScopeError, match="was not initialized"):
        TestClient(step3_better.app).get("/books/1")


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_the_whole_group_is_closed_on_a_sunday(method: str) -> None:
    app = step3_better.app
    app.dependency_overrides[step3_better.get_today] = lambda: date(2026, 12, 27)
    try:
        assert TestClient(app).request(method, "/loans/1").status_code == 409
    finally:
        app.dependency_overrides.clear()
