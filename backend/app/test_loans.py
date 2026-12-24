"""Tests for lending, reviewing and deleting books."""

from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, select
from sqlalchemy.orm import Session, joinedload, sessionmaker

from app.loans import bring_back, get_today
from app.main import app
from app.models import Loan, Review


@pytest.fixture(autouse=True)
def two_members(client: TestClient) -> Iterator[None]:
    """Asha and Ravi are members, and today is 1 March 2026."""
    app.dependency_overrides[get_today] = lambda: date(2026, 3, 1)
    for name in ("Asha", "Ravi"):
        member = {"name": name, "email": f"{name.lower()}@example.com"}
        assert client.post("/members", json=member).status_code == 201
    yield


def lend(client: TestClient, book_id: int, member_id: int) -> tuple[int, dict]:
    loan = {"book_id": book_id, "member_id": member_id}
    response = client.post("/loans", json=loan)
    return response.status_code, response.json()


def copies(client: TestClient, book_id: int) -> int:
    return client.get(f"/books/{book_id}").json()["copies"]


def test_a_book_is_lent_and_comes_back(client: TestClient) -> None:
    assert lend(client, 1, 1) == (
        201,
        {
            "id": 1,
            "due_on": "2026-03-29",
            "book": {"id": 1, "title": "Dune"},
            "member": {"id": 1, "name": "Asha"},
        },
    )
    assert copies(client, 1) == 0
    assert lend(client, 1, 2)[1]["code"] == "no_copy_left"
    assert client.delete("/loans/1").status_code == 204
    assert copies(client, 1) == 1
    assert client.delete("/loans/1").json()["code"] == "loan_not_found"
    assert copies(client, 1) == 1


@pytest.mark.parametrize(
    ("book_id", "member_id", "code"),
    [(99, 1, "book_not_found"), (1, 99, "member_not_found")],
)
def test_a_loan_needs_a_real_book_and_a_real_member(
    client: TestClient, book_id: int, member_id: int, code: str
) -> None:
    status, answer = lend(client, book_id, member_id)
    assert (status, answer["code"]) == (404, code)
    assert copies(client, 1) == 1


def test_the_list_sends_the_same_number_of_questions_for_any_length(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    engine: Engine = new_session.kw["bind"]
    commands = []

    @event.listens_for(engine, "before_cursor_execute")
    def write_down(connection, cursor, command, *rest) -> None:  # noqa: ANN001, ANN002
        commands.append(command)

    def questions() -> int:
        commands.clear()
        assert client.get("/loans").status_code == 200
        return len(commands)

    lend(client, 1, 1)
    for_one = questions()
    for book_id in (2, 2, 3):
        lend(client, book_id, 2)
    assert questions() == for_one == 1
    titles = [loan["book"]["title"] for loan in client.get("/loans").json()]
    assert titles == ["Kim", "Emma", "Emma", "Dune"]


def test_a_lent_book_cannot_be_deleted(client: TestClient) -> None:
    lend(client, 1, 1)
    response = client.delete("/books/1")
    assert (response.status_code, response.json()["code"]) == (409, "book_is_lent")
    client.delete("/loans/1")
    assert client.delete("/books/1").status_code == 204
    assert client.get("/books/1").status_code == 404


def test_a_member_reviews_a_book_once(client: TestClient) -> None:
    review = {"member_id": 1, "stars": 5, "comment": "Wonderful"}
    assert client.post("/books/1/reviews", json=review).json() == review
    again = client.post("/books/1/reviews", json=review | {"stars": 1})
    assert (again.status_code, again.json()["code"]) == (409, "already_reviewed")
    assert client.get("/books/1/reviews").json() == [review]
    assert client.get("/books/2/reviews").json() == []


def test_reviews_go_with_the_book(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    client.post("/books/3/reviews", json={"member_id": 1, "stars": 5})
    assert client.delete("/books/3").status_code == 204
    with new_session() as session:
        assert session.scalars(select(Review)).all() == []


def test_a_repeated_return_does_not_end_another_loan(client: TestClient) -> None:
    lend(client, 1, 1)
    client.delete("/loans/1")
    assert lend(client, 1, 2)[1]["id"] == 2
    assert client.delete("/loans/1").status_code == 404
    assert copies(client, 1) == 0


def test_correcting_a_title_does_not_change_the_copies(client: TestClient) -> None:
    lend(client, 1, 1)
    facts = {"title": "DUNE", "author": "Frank Herbert", "pages": 412}
    assert client.put("/books/1", json=facts).json()["copies"] == 0
    assert client.put("/books/1", json=facts | {"copies": 5}).status_code == 422


def test_two_returns_at_once_lose_no_copy(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    for member_id in (1, 2):
        lend(client, 2, member_id)
    with new_session() as first, new_session() as second:
        both = [joinedload(Loan.book)]
        loans = [
            (first, first.get_one(Loan, 1, options=both)),
            (second, second.get_one(Loan, 2, options=both)),
        ]
        for session, loan in loans:
            bring_back(loan.id, session)
    assert copies(client, 2) == 2


@pytest.mark.parametrize("change", [{"stars": 0}, {"stars": 6}, {"book_id": 2}])
def test_a_bad_review_is_refused(client: TestClient, change: dict[str, int]) -> None:
    review = {"member_id": 1, "stars": 5}
    assert client.post("/books/1/reviews", json=review | change).status_code == 422
