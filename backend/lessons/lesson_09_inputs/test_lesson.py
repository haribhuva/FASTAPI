"""Proves the claims made in lesson 9."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_09_inputs import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app, raise_server_exceptions=False)
better = TestClient(step3_better.app)


def test_query_values_narrow_down_the_list() -> None:
    assert works.get("/books?word=e").json()[:2] == ["Dune", "Emma"]
    assert works.get("/books?word=e&limit=1").json() == ["Dune"]


def test_the_path_says_which_book() -> None:
    assert works.get("/books/2").json() == {"title": "Emma"}


def test_text_in_place_of_a_number_is_refused() -> None:
    response = works.get("/books/two")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "book_id"]


def test_the_body_carries_new_data(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(step1_works, "BOOKS", dict(step1_works.BOOKS))
    response = works.post("/books", json={"title": "Persuasion"})
    assert response.status_code == 201
    assert works.get(f"/books/{response.json()['id']}").json() == {
        "title": "Persuasion"
    }


def test_a_missing_value_in_the_body_is_refused() -> None:
    assert works.post("/books", json={}).status_code == 422


def test_headers_and_cookies_describe_the_visitor() -> None:
    client = TestClient(step1_works.app, cookies={"favourite_shelf": "history"})
    response = client.get("/greeting", headers={"Accept-Language": "hi"})
    assert response.json() == {"language": "hi", "favourite_shelf": "history"}


def test_the_general_address_catches_the_fixed_one() -> None:
    assert broken.get("/books/newest").status_code == 422
    assert better.get("/books/newest").json() == {"title": "Book 100000"}


def test_minus_one_sends_almost_the_whole_library() -> None:
    assert len(broken.get("/books?limit=-1").json()) == 99_999


@pytest.mark.parametrize("limit", [-1, 0, 101, 1_000_000])
def test_the_repaired_app_refuses_silly_limits(limit: int) -> None:
    assert better.get(f"/books?limit={limit}").status_code == 422


def test_a_missing_book_is_a_404_and_not_a_crash() -> None:
    assert broken.get("/books/999999").status_code == 500
    assert better.get("/books/999999").status_code == 404
    assert better.get("/books/0").status_code == 422


def test_the_password_leaves_the_address() -> None:
    details = {"name": "asha", "password": "not-a-real-password"}
    response = better.post("/login", json=details)
    assert response.json() == {"welcome": True}
    assert "password" not in str(response.request.url)
    assert "password" in str(broken.get("/login", params=details).request.url)
