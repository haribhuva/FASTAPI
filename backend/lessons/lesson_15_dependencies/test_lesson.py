"""Proves the claims made in lesson 15."""

from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_15_dependencies import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app)

A_SUNDAY = date(2026, 12, 27)
A_MONDAY = date(2026, 12, 28)
ACTIONS = ["borrow", "renew", "reserve"]


@pytest.fixture(autouse=True)
def forget_replacements() -> Iterator[None]:
    yield
    step3_better.app.dependency_overrides.clear()


def test_both_functions_share_the_search() -> None:
    assert works.get("/books/1").json()["title"] == "Dune"
    assert works.get("/books/1/reading-time").json() == {"hours": 10}
    for path in ("/books/9", "/books/9/reading-time"):
        assert works.get(path).status_code == 404


def test_the_path_still_appears_in_the_guide() -> None:
    guide = works.get("/openapi.json").json()
    parameters = guide["paths"]["/books/{book_id}/reading-time"]["get"]["parameters"]
    assert [item["name"] for item in parameters] == ["book_id"]


def test_one_copy_of_the_rule_was_forgotten(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeDate(date):
        @classmethod
        def today(cls) -> date:
            return A_SUNDAY

    monkeypatch.setattr(step2_breaks, "date", FakeDate)
    found = [broken.post(f"/books/1/{action}").status_code for action in ACTIONS]
    assert found == [409, 409, 200]


@pytest.mark.parametrize(("day", "status"), [(A_SUNDAY, 409), (A_MONDAY, 200)])
@pytest.mark.parametrize("action", ACTIONS)
def test_the_shared_rule_works_everywhere(day: date, status: int, action: str) -> None:
    step3_better.app.dependency_overrides[step3_better.get_today] = lambda: day
    assert better.post(f"/books/1/{action}").status_code == status


def test_a_shared_dependency_runs_once_for_each_request() -> None:
    calls = []

    def count() -> date:
        calls.append(1)
        return A_MONDAY

    step3_better.app.dependency_overrides[step3_better.get_today] = count
    better.post("/books/1/borrow")  # both borrow and check_open ask for the date
    assert len(calls) == 1
    better.post("/books/1/borrow")
    assert len(calls) == 2
