"""Tests for the Smart Library API."""

from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.members import joins
from app.models import Member

PERSUASION = {"title": "Persuasion", "author": "Jane Austen", "pages": 249}
SECRET = "a quiet reading room"
ASHA = {"name": "Asha", "email": "asha@example.com", "password": SECRET}


def test_the_library_is_open(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert response.json() == {"message": "Welcome to the Smart Library"}


def test_every_book_has_a_title_and_an_author(client: TestClient) -> None:
    response = client.get("/books")
    assert response.status_code == 200
    books = response.json()
    assert len(books) == 3
    for book in books:
        assert book["title"]
        assert book["author"]


def test_a_search_ignores_capital_letters(client: TestClient) -> None:
    books = client.get("/books", params={"word": "EMMA"}).json()
    assert [book["title"] for book in books] == ["Emma"]


def test_a_limit_makes_the_list_shorter(client: TestClient) -> None:
    assert len(client.get("/books?limit=2").json()) == 2


@pytest.mark.parametrize("limit", ["0", "-1", "1001", "many"])
def test_a_bad_limit_is_refused(client: TestClient, limit: str) -> None:
    assert client.get("/books", params={"limit": limit}).status_code == 422


def test_one_book_can_be_shown(client: TestClient) -> None:
    response = client.get("/books/2")
    assert response.status_code == 200
    assert response.json()["id"] == 2
    assert response.json()["title"] == "Emma"


def test_a_missing_book_gives_404(client: TestClient) -> None:
    response = client.get("/books/999")
    assert response.status_code == 404
    assert response.json() == {"code": "book_not_found", "detail": "Book not found"}


def test_a_new_book_can_be_added_and_found(client: TestClient) -> None:
    response = client.post("/books", json=PERSUASION)
    assert response.status_code == 201
    book = response.json()
    assert book == PERSUASION | {"id": 4, "copies": 1, "about": ""}
    assert client.get("/books/4").json() == book


@pytest.mark.parametrize(
    "change", [{"title": " "}, {"pages": -1}, {"copies": 0}, {"copys": 5}, {"id": 99}]
)
def test_a_bad_book_is_refused_and_not_saved(
    client: TestClient, change: dict[str, object]
) -> None:
    assert client.post("/books", json=PERSUASION | change).status_code == 422
    assert len(client.get("/books").json()) == 3


def test_a_member_can_join_without_showing_their_email(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    response = client.post("/members", json=ASHA)
    assert response.status_code == 201
    assert response.json() == {"id": 1, "name": "Asha"}
    assert client.get("/members/1").json() == {"id": 1, "name": "Asha"}
    with new_session() as session:
        assert session.get_one(Member, 1).email == "asha@example.com"


def test_a_visitor_cannot_set_facts_that_are_not_theirs(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    response = client.post("/members", json=ASHA | {"is_librarian": True})
    assert response.status_code == 422
    with new_session() as session:
        assert session.scalars(select(Member)).all() == []


def test_a_missing_member_gives_404(client: TestClient) -> None:
    assert client.get("/members/1").status_code == 404


def test_a_book_can_be_replaced_twice_with_the_same_result(client: TestClient) -> None:
    first = client.put("/books/1", json=PERSUASION)
    second = client.put("/books/1", json=PERSUASION)
    assert first.status_code == 200
    assert first.json() == second.json()
    assert client.get("/books/1").json()["title"] == "Persuasion"
    assert len(client.get("/books").json()) == 3


def test_replacing_follows_the_same_rules_as_showing_and_adding(
    client: TestClient,
) -> None:
    assert client.put("/books/999999", json=PERSUASION).status_code == 404
    assert client.put("/books/0", json=PERSUASION).status_code == 422
    assert client.put("/books/1", json=PERSUASION | {"pages": 0}).status_code == 422


def test_many_books_at_once_all_get_their_own_number(client: TestClient) -> None:
    def add(_: int) -> int:
        number: int = client.post("/books", json=PERSUASION).json()["id"]
        return number

    with ThreadPoolExecutor(max_workers=8) as pool:
        numbers = list(pool.map(add, range(40)))
    assert len(set(numbers)) == 40
    assert len(client.get("/books?limit=100").json()) == 43


def test_a_percent_sign_is_only_a_percent_sign(client: TestClient) -> None:
    # As a wildcard, it would find Dune.
    assert client.get("/books", params={"word": "dun%"}).json() == []


def test_the_same_email_address_cannot_join_twice(client: TestClient) -> None:
    assert client.post("/members", json=ASHA).status_code == 201
    response = client.post("/members", json=ASHA | {"name": "Someone else"})
    assert response.status_code == 409
    assert response.json()["code"] == "email_taken"


def test_a_refused_member_does_not_disturb_the_next_one(client: TestClient) -> None:
    for _ in range(20):  # more than the pool has connections
        client.post("/members", json=ASHA)
        joins.forget()  # one address may not try so often
    ravi = ASHA | {"name": "Ravi", "email": "ravi@example.com"}
    assert client.post("/members", json=ravi).status_code == 201


@pytest.mark.parametrize("path", ["/books/99999999999999999999", "/members/2147483648"])
def test_a_number_that_no_column_can_hold_is_refused(
    client: TestClient, path: str
) -> None:
    assert client.get(path).status_code == 422


def test_pages_of_books(client: TestClient) -> None:
    def numbers(address: str) -> list[int]:
        return [book["id"] for book in client.get(address).json()]

    assert numbers("/books?limit=2") == [1, 2]
    # A book that disappears between two pages does not move the next page.
    client.delete("/books/1")
    assert numbers("/books?limit=2&after=2") == [3]
    assert numbers("/books?limit=2&after=3") == []
    assert client.get("/books?after=-1").status_code == 422
