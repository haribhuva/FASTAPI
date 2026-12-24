"""Proves the claims made in lesson 11."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_11_output_models import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app)

ASHA = {
    "name": "Asha",
    "email": "asha@example.com",
    "password": "not-a-real-password",
}


@pytest.fixture(autouse=True)
def start_with_no_members() -> Iterator[None]:
    step2_breaks.MEMBERS.clear()
    step3_better.MEMBERS.clear()
    yield


def test_only_public_facts_come_out() -> None:
    assert works.post("/members", json=ASHA).json() == {"id": 1, "name": "Asha"}


def test_the_broken_version_shows_every_password() -> None:
    broken.post("/members", json=ASHA)
    assert broken.get("/members").json()[0]["password"] == ASHA["password"]


def test_the_broken_version_lets_a_visitor_become_a_librarian() -> None:
    response = broken.post("/members", json=ASHA | {"is_librarian": True})
    assert response.json()["is_librarian"] is True


def test_the_better_version_keeps_the_record_but_hides_it() -> None:
    better.post("/members", json=ASHA)
    assert better.get("/members").json() == [{"id": 1, "name": "Asha"}]
    stored = step3_better.MEMBERS[0]
    assert stored.email == ASHA["email"]
    assert stored.password.get_secret_value() == ASHA["password"]
    assert ASHA["password"] not in repr(stored)


def test_the_better_version_refuses_a_visitor_who_claims_power() -> None:
    response = better.post("/members", json=ASHA | {"is_librarian": True})
    assert response.status_code == 422
    assert step3_better.MEMBERS == []


def test_a_422_repeats_the_refused_value_to_its_sender() -> None:
    response = better.post("/members", json=ASHA | {"password": "short"})
    assert response.json()["detail"][0]["input"] == "short"


def test_a_missing_field_repeats_the_whole_body_with_its_password() -> None:
    without_name = {key: value for key, value in ASHA.items() if key != "name"}
    response = better.post("/members", json=without_name)
    assert response.status_code == 422
    assert ASHA["password"] in response.text


def test_the_guide_never_describes_the_stored_model() -> None:
    schemas = better.get("/openapi.json").json()["components"]["schemas"]
    assert "PublicMember" in schemas
    assert "StoredMember" not in schemas
