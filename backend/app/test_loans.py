"""Tests for lending, reviewing and deleting books."""

from collections.abc import Iterator
from datetime import date
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, event, select
from sqlalchemy.orm import Session, joinedload, sessionmaker

from app.conftest import LIBRARIAN, act_as
from app.loans import bring_back, get_today
from app.main import app
from app.models import Loan, Member, Review

ASHA = Member(id=1, name="Asha", email="asha@example.com", is_librarian=False)


@pytest.fixture(autouse=True)
def two_members(client: TestClient) -> Iterator[None]:
    """Asha and Ravi are members, and today is 1 March 2026."""
    app.dependency_overrides[get_today] = lambda: date(2026, 3, 1)
    for name in ("Asha", "Ravi"):
        email = f"{name.lower()}@example.com"
        member = {"name": name, "email": email, "password": "a quiet reading room"}
        assert client.post("/members", json=member).status_code == 201
    yield


def lend(
    client: TestClient, book_id: int, member_id: int
) -> tuple[int, dict[str, Any]]:
    loan = {"book_id": book_id, "member_id": member_id}
    response = client.post("/loans", json=loan)
    return response.status_code, response.json()


def copies(client: TestClient, book_id: int) -> int:
    count: int = client.get(f"/books/{book_id}").json()["copies"]
    return count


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
    def write_down(
        connection: object, cursor: object, command: str, *rest: object
    ) -> None:
        commands.append(command)

    def questions() -> int:
        commands.clear()
        assert client.get("/loans").status_code == 200
        return len(commands)

    lend(client, 1, 1)
    for_one = questions()
    for book_id, member_id in ((2, 1), (2, 2), (3, 2)):
        lend(client, book_id, member_id)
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
    act_as(ASHA)
    review = {"stars": 5, "comment": "Wonderful"}
    saved = client.post("/books/1/reviews", json=review)
    assert saved.json() == review | {"member_id": 1}
    again = client.post("/books/1/reviews", json=review | {"stars": 1})
    assert (again.status_code, again.json()["code"]) == (409, "already_reviewed")
    assert client.get("/books/1/reviews").json() == [saved.json()]
    assert client.get("/books/2/reviews").json() == []


def test_reviews_go_with_the_book(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    act_as(ASHA)
    assert client.post("/books/3/reviews", json={"stars": 5}).status_code == 201
    act_as(LIBRARIAN)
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
            bring_back(loan.id, session, LIBRARIAN)
    assert copies(client, 2) == 2


@pytest.mark.parametrize("change", [{"stars": 0}, {"stars": 6}, {"member_id": 2}])
def test_a_bad_review_is_refused(client: TestClient, change: dict[str, int]) -> None:
    act_as(ASHA)
    review = {"stars": 5}
    assert client.post("/books/1/reviews", json=review | change).status_code == 422


def lend_with_key(
    client: TestClient, key: str, **change: int
) -> tuple[int, dict[str, Any]]:
    loan = {"book_id": 2, "member_id": 1} | change
    response = client.post("/loans", json=loan, headers={"Idempotency-Key": key})
    return response.status_code, response.json()


def test_a_repeated_request_gets_the_same_answer(client: TestClient) -> None:
    first = lend_with_key(client, "asha-wants-emma")
    assert first[0] == 201
    assert lend_with_key(client, "asha-wants-emma") == first
    assert copies(client, 2) == 1
    # Even after the book has come back, the old request must not lend again.
    client.delete(f"/loans/{first[1]['id']}")
    assert lend_with_key(client, "asha-wants-emma") == first
    assert copies(client, 2) == 2


def test_another_key_is_another_loan(client: TestClient) -> None:
    lend_with_key(client, "first-visit")
    lend_with_key(client, "second-visit", member_id=2)
    assert copies(client, 2) == 0


def test_one_member_cannot_empty_the_shelves(client: TestClient) -> None:
    book = {"title": "Statistics", "author": "A. Teacher", "pages": 300, "copies": 40}
    numbers = [client.post("/books", json=book).json()["id"] for _ in range(6)]
    answers = [lend(client, number, 1) for number in [numbers[0], *numbers]]
    assert [status for status, _ in answers] == [201, 409, 201, 201, 201, 201, 409]
    assert answers[1][1]["code"] == "has_book_already"
    assert answers[-1][1]["code"] == "too_many_loans"


def test_a_key_cannot_be_used_for_something_else(client: TestClient) -> None:
    lend_with_key(client, "asha-wants-emma")
    status, answer = lend_with_key(client, "asha-wants-emma", member_id=2)
    assert (status, answer["code"]) == (422, "key_used_differently")
    assert copies(client, 2) == 1


def test_after_an_error_the_key_is_free(client: TestClient) -> None:
    lend(client, 1, 2)
    assert lend_with_key(client, "asha-wants-dune", book_id=1)[0] == 409
    client.delete("/loans/1")
    assert lend_with_key(client, "asha-wants-dune", book_id=1)[0] == 201


def test_a_crash_in_the_middle_of_lending_changes_nothing(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The copy is taken already when the program fails (lesson 68)."""

    def fail(loan: object) -> None:
        raise RuntimeError("the power is gone")

    monkeypatch.setattr("app.loans.PublicLoan.model_validate", fail)
    with pytest.raises(RuntimeError):
        lend(client, 1, 1)
    monkeypatch.undo()
    assert copies(client, 1) == 1
    assert client.get("/loans").json() == []


def test_a_return_locks_the_book_before_the_loan(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    # Deleting a book takes the same order. With another one, both could wait
    # for each other (lesson 40).
    lend(client, 1, 1)
    commands = []

    @event.listens_for(new_session.kw["bind"], "before_cursor_execute")
    def write_down(
        connection: object, cursor: object, command: str, *rest: object
    ) -> None:
        commands.append(command.split()[0])

    assert client.delete("/loans/1").status_code == 204
    assert commands == ["SELECT", "UPDATE", "DELETE"]


def test_pages_of_loans(client: TestClient) -> None:
    for book_id in (1, 2, 3):
        lend(client, book_id, 1)
    first = [loan["id"] for loan in client.get("/loans?limit=2").json()]
    # A new loan arrives. It belongs before the first page, not into the second.
    lend(client, 2, 2)
    second = [loan["id"] for loan in client.get("/loans?limit=2&before=2").json()]
    assert (first, second) == ([3, 2], [1])
