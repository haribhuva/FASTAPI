"""Who may do what? Every route must be in one of these lists."""

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Route

from app.conftest import act_as
from app.main import app
from app.models import Member

ASHA = Member(id=1, name="Asha", email="asha@example.com", is_librarian=False)
BEN = Member(id=2, name="Ben", email="ben@example.com", is_librarian=False)
SECRET = "a quiet reading room"
BOOK = {"title": "Persuasion", "author": "Jane Austen", "pages": 249}

EVERYBODY = {
    ("GET", "/"),
    ("GET", "/health/live"),
    ("GET", "/health/ready"),
    ("GET", "/books"),
    ("GET", "/books/best"),
    ("GET", "/books/by-meaning"),
    ("GET", "/books/{book_id}"),
    ("GET", "/books/{book_id}/reviews"),
    ("GET", "/books/{book_id}/reviews/summary"),
    ("POST", "/members"),
    ("POST", "/login"),
    ("POST", "/logout"),
}
MEMBERS = {
    ("GET", "/me"),
    ("DELETE", "/me/sessions"),
    ("PUT", "/me/password"),
    ("POST", "/books/{book_id}/reviews"),
    ("DELETE", "/books/{book_id}/reviews/{member_id}"),
    ("GET", "/loans"),
    ("POST", "/loans"),
    ("POST", "/ask"),
    ("POST", "/ask/stream"),
    ("POST", "/assistant"),
    ("GET", "/me/ai-budget"),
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


def test_no_route_is_hidden_from_this_list() -> None:
    own_pages = {"/openapi.json", "/docs", "/docs/oauth2-redirect", "/redoc"}
    waiting, seen = list(app.routes), 0
    while waiting:
        route = waiting.pop()
        if hasattr(route, "original_router"):  # what include_router has added
            waiting += route.original_router.routes
            continue
        assert isinstance(route, Route)
        if route.path not in own_pages:
            seen += 1
            assert route.include_in_schema, route.path
    assert seen == len(EVERYBODY | MEMBERS | LIBRARIANS)


def names_in(schema: object, parts: dict[str, object]) -> set[str]:
    """All names of fields in the description of an answer, also deep inside."""
    if isinstance(schema, list):
        return set().union(*(names_in(one, parts) for one in schema))
    if not isinstance(schema, dict):
        return set()
    if "$ref" in schema:
        return names_in(parts[schema["$ref"].split("/")[-1]], parts)
    found = set(schema.get("properties", {}))
    return found.union(*(names_in(one, parts) for one in schema.values()))


def test_no_answer_has_a_secret_field() -> None:
    """If somebody adds a column to a model, it must not leave the app (lesson 69)."""
    facts = app.openapi()
    parts = facts["components"]["schemas"]
    for path, methods in facts["paths"].items():
        for route in methods.values():
            good = [route["responses"].get(code, {}) for code in ("200", "201")]
            names = names_in(good, parts)
            # An answer without a model could contain anything.
            assert names or "204" in route["responses"] or path == "/", path
            assert not names & {"password", "password_hash", "fingerprint", "key"}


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
