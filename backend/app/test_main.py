"""Tests for the Smart Library API."""

import sys
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient

from app.books import BOOKS, NewBook, add_book, list_books
from app.main import app
from app.members import MEMBERS

client = TestClient(app)

PERSUASION = {"title": "Persuasion", "author": "Jane Austen", "pages": 249}
ASHA = {"name": "Asha", "email": "asha@example.com"}


@pytest.fixture(autouse=True)
def keep_the_shelves_tidy() -> Iterator[None]:
    """Put the books back after each test, so that tests cannot disturb each other."""
    before = dict(BOOKS)
    yield
    MEMBERS.clear()
    BOOKS.clear()
    BOOKS.update(before)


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


@pytest.mark.parametrize("limit", ["0", "-1", "1001", "many"])
def test_a_bad_limit_is_refused(limit: str) -> None:
    assert client.get("/books", params={"limit": limit}).status_code == 422


def test_one_book_can_be_shown() -> None:
    response = client.get("/books/2")
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert response.json()["title"] == "Emma"


def test_a_missing_book_gives_404() -> None:
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json() == {"code": "book_not_found", "detail": "Book not found"}


def test_a_new_book_can_be_added_and_found() -> None:
    response = client.post("/books", json=PERSUASION)
    assert response.status_code == 201
    book = response.json()
    assert book == PERSUASION | {"id": 4, "copies": 1}
    assert client.get("/books/4").json() == book


@pytest.mark.parametrize(
    "change", [{"title": " "}, {"pages": -1}, {"copies": 0}, {"copys": 5}, {"id": 99}]
)
def test_a_bad_book_is_refused_and_not_saved(change: dict[str, object]) -> None:
    assert client.post("/books", json=PERSUASION | change).status_code == 422
    assert len(client.get("/books").json()) == 3


def test_a_member_can_join_without_showing_their_email() -> None:
    response = client.post("/members", json=ASHA)
    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Asha"}
    assert client.get("/members/1").json() == {"id": 1, "name": "Asha"}
    assert MEMBERS[1].email == "asha@example.com"


def test_a_visitor_cannot_set_facts_that_are_not_theirs() -> None:
    response = client.post("/members", json=ASHA | {"is_librarian": True})
    assert response.status_code == 422
    assert MEMBERS == {}


def test_a_missing_member_gives_404() -> None:
    assert client.get("/members/1").status_code == 404


def test_a_book_can_be_replaced_twice_with_the_same_result() -> None:
    first = client.put("/books/1", json=PERSUASION)
    second = client.put("/books/1", json=PERSUASION)
    assert first.status_code == 200
    assert first.json() == second.json()
    assert client.get("/books/1").json()["title"] == "Persuasion"
    assert len(client.get("/books").json()) == 3


def test_replacing_follows_the_same_rules_as_showing_and_adding() -> None:
    assert client.put("/books/999999", json=PERSUASION).status_code == 404
    assert client.put("/books/0", json=PERSUASION).status_code == 422
    assert client.put("/books/1", json=PERSUASION | {"pages": 0}).status_code == 422


def test_many_books_at_once_all_get_their_own_number() -> None:
    # A thread switch is very rare here, so we ask Python to switch often.
    before = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        with ThreadPoolExecutor(max_workers=8) as pool:
            books = list(pool.map(add_book, [NewBook(**PERSUASION)] * 400))
    finally:
        sys.setswitchinterval(before)
    assert len({book.id for book in books}) == 400


def test_books_can_be_listed_while_others_are_added() -> None:
    before = sys.getswitchinterval()
    sys.setswitchinterval(1e-6)
    try:
        with ThreadPoolExecutor(max_workers=4) as pool:
            adding = pool.map(add_book, [NewBook(**PERSUASION)] * 1_000)
            readers = [pool.submit(list_books, "", 10) for _ in range(1_000)]
            assert all(len(reader.result()) == 10 for reader in readers[-10:])
            for reader in readers:
                reader.result()  # raises the error of the request, if there was one
            assert len(list(adding)) == 1_000
    finally:
        sys.setswitchinterval(before)
