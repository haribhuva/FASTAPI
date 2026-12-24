"""Who may do what? Every route must be in one of these lists."""

import pytest
from fastapi.testclient import TestClient

from app.conftest import act_as
from app.main import app
from app.models import Member

ASHA = Member(id=1, name="Asha", email="asha@example.com", is_librarian=False)
BEN = Member(id=2, name="Ben", email="ben@example.com", is_librarian=False)
SECRET = "a quiet reading room"
BOOK = {"title": "Persuasion", "author": "Jane Austen", "pages": 249}

EVERYBODY = {
    ("GET", "/"),
    ("GET", "/books"),
    ("GET", "/books/{book_id}"),
    ("GET", "/books/{book_id}/reviews"),
    ("POST", "/members"),
    ("POST", "/login"),
    ("POST", "/logout"),
}
MEMBERS = {
    ("GET", "/me"),
    ("DELETE", "/me/sessions"),
    ("PUT", "/me/password"),
    ("POST", "/books/{book_id}/reviews"),
    ("GET", "/loans"),
    ("POST", "/loans"),
}
LIBRARIANS = {
    ("POST", "/books"),
    ("PUT", "/books/{book_id}"),
    ("DELETE", "/books/{book_id}"),
    ("GET", "/members/{member_id}"),
    ("DELETE", "/loans/{loan_id}"),
}


def test_nobody_forgot_to_think_about_a_route() -> None:
    routes = {
        (method.upper(), path)
        for path, methods in app.openapi()["paths"].items()
        for method in methods
    }
    assert routes == EVERYBODY | MEMBERS | LIBRARIANS


def ask(client: TestClient, method: str, path: str) -> int:
    for name in ("book_id", "member_id", "loan_id"):
        path = path.replace(f"{{{name}}}", "1")
    return client.request(method, path).status_code


@pytest.mark.parametrize(("method", "path"), sorted(MEMBERS | LIBRARIANS))
def test_a_visitor_must_log_in(visitor: TestClient, method: str, path: str) -> None:
    assert ask(visitor, method, path) == 401


@pytest.mark.parametrize(("method", "path"), sorted(LIBRARIANS))
def test_a_member_is_not_a_librarian(
    visitor: TestClient, method: str, path: str
) -> None:
    act_as(ASHA)
    assert ask(visitor, method, path) == 403


@pytest.fixture
def two_members(client: TestClient) -> TestClient:
    for member in (ASHA, BEN):
        facts = {"name": member.name, "email": member.email, "password": SECRET}
        assert client.post("/members", json=facts).status_code == 201
    return client


def test_members_see_only_their_own_loans(two_members: TestClient) -> None:
    for book_id, member_id in ((1, 1), (2, 2)):
        loan = {"book_id": book_id, "member_id": member_id}
        assert two_members.post("/loans", json=loan).status_code == 201
    assert len(two_members.get("/loans").json()) == 2
    act_as(BEN)
    assert [loan["member"]["name"] for loan in two_members.get("/loans").json()] == [
        "Ben"
    ]


def test_members_borrow_only_for_themselves(two_members: TestClient) -> None:
    act_as(ASHA)
    for member_id, status in ((2, 403), (1, 201)):
        loan = {"book_id": 2, "member_id": member_id}
        assert two_members.post("/loans", json=loan).status_code == status


def test_a_key_of_another_member_shows_nothing(two_members: TestClient) -> None:
    key = {"Idempotency-Key": "the-same-key"}
    act_as(ASHA)
    ashas = two_members.post("/loans", json={"book_id": 2, "member_id": 1}, headers=key)
    act_as(BEN)
    bens = two_members.post("/loans", json={"book_id": 2, "member_id": 2}, headers=key)
    assert (ashas.status_code, bens.status_code) == (201, 201)
    assert ashas.json()["id"] != bens.json()["id"]
