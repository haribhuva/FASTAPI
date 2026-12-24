"""Proves the claims made in lesson 10."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_10_pydantic import step1_works, step2_breaks, step3_better

works = TestClient(step1_works.app)
broken = TestClient(step2_breaks.app)
better = TestClient(step3_better.app)

GOOD_BOOK = {
    "title": "Dune",
    "author": "Frank Herbert",
    "pages": 412,
    "isbn": "978-0-441-17271-9",
}


def test_all_problems_are_reported_at_once() -> None:
    response = works.post("/books", json={"title": "Dune", "pages": "many"})
    assert response.status_code == 422
    places = [problem["loc"] for problem in response.json()["detail"]]
    assert places == [["body", "author"], ["body", "pages"]]


def test_text_that_looks_like_a_number_becomes_a_number() -> None:
    book = {"title": "Dune", "author": "Frank Herbert", "pages": "412"}
    assert works.post("/books", json=book).json()["pages"] == 412


def test_the_broken_version_accepts_nonsense() -> None:
    nonsense = {"title": "", "author": " ", "pages": -412, "copies": 0}
    assert broken.post("/books", json=nonsense).status_code == 201


def test_the_broken_version_loses_a_misspelled_field() -> None:
    book = {"title": "Emma", "author": "Jane Austen", "pages": 474, "copys": 5}
    assert broken.post("/books", json=book).json()["copies"] == 1


def test_a_good_book_is_accepted_and_tidied() -> None:
    response = better.post("/books", json=GOOD_BOOK | {"title": "  Dune "})
    assert response.status_code == 201
    assert response.json()["title"] == "Dune"
    assert response.json()["isbn"] == "9780441172719"


@pytest.mark.parametrize(
    "change",
    [
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 201},
        {"pages": 0},
        {"pages": 20_001},
        {"copies": 0},
        {"copys": 5},
        {"isbn": "978-0-441-17271-8"},
        {"isbn": "123"},
        {"isbn": "97804411727１9"},
    ],
)
def test_the_better_version_refuses_nonsense(change: dict[str, object]) -> None:
    before = len(step3_better.BOOKS)
    assert better.post("/books", json=GOOD_BOOK | change).status_code == 422
    assert len(step3_better.BOOKS) == before
