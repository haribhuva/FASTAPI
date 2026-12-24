"""Tests for the Smart Library API."""

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_the_library_is_open() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Smart Library"}


def test_every_book_has_a_title_and_an_author() -> None:
    response = client.get("/books")
    assert response.status_code == 200
    books = response.json()
    assert len(books) == 3
    for book in books:
        assert book["title"]
        assert book["author"]


def test_a_search_ignores_capital_letters() -> None:
    books = client.get("/books", params={"word": "EMMA"}).json()
    assert [book["title"] for book in books] == ["Emma"]


def test_a_limit_makes_the_list_shorter() -> None:
    assert len(client.get("/books?limit=2").json()) == 2


@pytest.mark.parametrize("limit", ["0", "-1", "101", "many"])
def test_a_bad_limit_is_refused(limit: str) -> None:
    assert client.get("/books", params={"limit": limit}).status_code == 422


def test_one_book_can_be_shown() -> None:
    response = client.get("/books/2")
    assert response.status_code == 200
    assert response.json() == {"id": 2, "title": "Emma", "author": "Jane Austen"}


def test_a_missing_book_gives_404() -> None:
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json() == {"detail": "Book not found"}
