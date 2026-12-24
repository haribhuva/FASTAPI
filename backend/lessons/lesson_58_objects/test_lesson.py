"""These tests check the claims of lesson 58. The first ones are the attacker's."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event

from lessons.lesson_58_objects import step1_works, step3_better
from lessons.lesson_58_objects.library import filled
from lessons.lesson_58_objects.step2_breaks import read_everything

ASHA = {"X-Member": "1"}


def test_the_first_version_gives_everything_away() -> None:
    assert len(read_everything(TestClient(step1_works.app), member_id=1)) == 4


@pytest.fixture
def client() -> TestClient:
    step3_better.app.state.engine = filled()
    return TestClient(step3_better.app)


def test_asha_finds_only_her_own_loans(client: TestClient) -> None:
    assert read_everything(client, member_id=1) == ["Dune", "Emma"]
    assert client.get("/loans", headers=ASHA).json() == ["Dune", "Emma"]


def test_a_foreign_loan_looks_like_no_loan(client: TestClient) -> None:
    foreign = client.get("/loans/2", headers=ASHA)
    missing = client.get("/loans/999", headers=ASHA)
    assert (foreign.status_code, foreign.text) == (missing.status_code, missing.text)


def test_asha_cannot_end_a_foreign_loan(client: TestClient) -> None:
    assert client.delete("/loans/2", headers=ASHA).status_code == 404
    assert len(read_everything(client, member_id=3)) == 4
    assert client.delete("/loans/1", headers=ASHA).status_code == 204
    assert len(read_everything(client, member_id=3)) == 3


def test_the_rule_costs_no_extra_question(client: TestClient) -> None:
    commands = []
    event.listen(
        step3_better.app.state.engine,
        "before_cursor_execute",
        lambda connection, cursor, command, *rest: commands.append(command),
    )
    client.get("/loans/1", headers=ASHA)
    assert len(commands) == 2  # who is asking, and the loan
