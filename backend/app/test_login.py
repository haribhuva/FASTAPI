"""Tests for login, logout and sessions. They use the real login."""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app.login import COOKIE, SESSION_TIME, get_now
from app.main import app
from app.make_librarian import make_librarian
from app.models import LoginSession, Member

SECRET = "a quiet reading room"
ASHA = {"name": "Asha", "email": "asha@example.com", "password": SECRET}
LOGIN = {"email": ASHA["email"], "password": SECRET}


@pytest.fixture
def asha(visitor: TestClient) -> TestClient:
    assert visitor.post("/members", json=ASHA).status_code == 201
    assert visitor.post("/login", json=LOGIN).status_code == 200
    return visitor


def test_the_way_in_and_out(asha: TestClient) -> None:
    me = asha.get("/me").json()
    assert me == {
        "id": 1,
        "name": "Asha",
        "email": "asha@example.com",
        "is_librarian": False,
    }
    old_token = asha.cookies[COOKIE]
    assert asha.post("/logout").status_code == 204
    assert asha.get("/me").status_code == 401
    # The session has ended on the server too, and not only in the browser.
    stolen = {"Cookie": f"{COOKIE}={old_token}"}
    assert asha.get("/me", headers=stolen).status_code == 401


@pytest.mark.parametrize(
    "change", [{"password": "wrong"}, {"email": "nobody@example.com"}]
)
def test_a_refusal_does_not_say_what_was_wrong(
    asha: TestClient, change: dict[str, str]
) -> None:
    answer = asha.post("/login", json=LOGIN | change)
    assert (answer.status_code, answer.json()["code"]) == (401, "wrong_login")


def test_nothing_secret_is_in_the_database(
    asha: TestClient, new_session: sessionmaker[Session]
) -> None:
    with new_session() as session:
        stored = session.get_one(Member, 1).password_hash
        assert stored is not None
        assert stored.startswith("$argon2id$")
        assert SECRET not in stored
        kept = session.scalars(select(LoginSession.fingerprint)).one()
    assert asha.cookies[COOKIE] != kept
    assert asha.get("/me", headers={"Cookie": f"{COOKIE}={kept}"}).status_code == 401


def test_the_cookie_is_protected(visitor: TestClient) -> None:
    visitor.post("/members", json=ASHA)
    header = visitor.post("/login", json=LOGIN).headers["set-cookie"].lower()
    for rule in ("httponly", "secure", "samesite=lax", "path=/"):
        assert rule in header


def test_a_session_ends_by_itself(asha: TestClient) -> None:
    later = datetime.now(UTC) + SESSION_TIME + timedelta(minutes=1)
    app.dependency_overrides[get_now] = lambda: later
    assert asha.get("/me").status_code == 401


def test_all_devices_can_be_logged_out(asha: TestClient) -> None:
    telephone = {"Cookie": f"{COOKIE}={asha.cookies[COOKIE]}"}
    asha.post("/login", json=LOGIN)
    assert asha.get("/me", headers=telephone).status_code == 200
    assert asha.delete("/me/sessions").status_code == 204
    assert asha.get("/me", headers=telephone).status_code == 401


def test_a_new_password_ends_all_other_sessions(asha: TestClient) -> None:
    thief = {"Cookie": f"{COOKIE}={asha.cookies[COOKIE]}"}
    change = {"old_password": SECRET, "new_password": "seven otters read novels"}
    wrong = change | {"old_password": "wrong"}
    assert asha.put("/me/password", json=wrong).status_code == 401
    assert asha.put("/me/password", json=change).status_code == 204
    assert asha.get("/me").status_code == 200
    assert asha.get("/me", headers=thief).status_code == 401
    assert asha.post("/login", json=LOGIN).status_code == 401


def test_a_login_during_a_change_of_password_is_refused(
    asha: TestClient,
    new_session: sessionmaker[Session],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The password changes exactly while the slow check is running."""

    def slow_check(password: str, stored: str | None) -> tuple[bool, None]:
        with new_session() as session:
            session.get_one(Member, 1).password_hash = "a new hash"
            session.commit()
        return True, None

    monkeypatch.setattr("app.login.check_password", slow_check)
    assert asha.post("/login", json=LOGIN).status_code == 401


def test_capitals_do_not_matter_in_an_email_address(asha: TestClient) -> None:
    loud = " Asha@Example.COM "
    assert asha.post("/members", json=ASHA | {"email": loud}).status_code == 409
    assert asha.post("/login", json=LOGIN | {"email": loud}).status_code == 200


def test_spaces_belong_to_the_password(visitor: TestClient) -> None:
    spaces = {"password": f"  {SECRET}  "}
    assert visitor.post("/members", json=ASHA | spaces).status_code == 201
    assert visitor.post("/login", json=LOGIN | spaces).status_code == 200
    assert visitor.post("/login", json=LOGIN).status_code == 401


def test_a_text_that_no_database_can_keep(visitor: TestClient) -> None:
    """PostgreSQL refuses the character NUL. SQLite does not mind."""
    strange = {"email": "a\0@example.com"}
    assert visitor.post("/login", json=LOGIN | strange).status_code in {401, 422}
    assert visitor.post("/members", json=ASHA | strange).status_code in {201, 422}


def test_a_member_without_a_password_cannot_log_in(
    visitor: TestClient, new_session: sessionmaker[Session]
) -> None:
    with new_session() as session:
        session.add(Member(name="Old", email="old@example.com"))
        session.commit()
    for password in ("", "there is no such member"):
        login = {"email": "old@example.com", "password": password}
        assert visitor.post("/login", json=login).status_code == 401


def test_a_short_password_is_refused_and_not_repeated(visitor: TestClient) -> None:
    answer = visitor.post("/members", json=ASHA | {"password": "Dune2026!"})
    assert answer.status_code == 422
    assert "Dune2026" not in answer.text


def test_a_librarian_is_made_on_the_server(
    asha: TestClient, new_session: sessionmaker[Session]
) -> None:
    book = {"title": "Persuasion", "author": "Jane Austen", "pages": 249}
    assert asha.post("/books", json=book).status_code == 403
    with new_session() as session:
        assert make_librarian(session, "asha@example.com")
        assert not make_librarian(session, "nobody@example.com")
    assert asha.post("/books", json=book).status_code == 201


def test_guessing_ends_soon_but_the_owner_can_log_in(asha: TestClient) -> None:
    wrong = LOGIN | {"password": "wrong"}
    answers = [asha.post("/login", json=wrong) for _ in range(6)]
    assert [answer.status_code for answer in answers] == [401] * 5 + [429]
    assert answers[-1].json()["code"] == "too_many_tries"
    assert 0 < int(answers[-1].headers["retry-after"]) <= 60
    # Even the right password must wait here, or the guesser would learn something.
    assert asha.post("/login", json=LOGIN).status_code == 429
    home = ("10.0.0.1", 5000)
    with TestClient(app, base_url="https://localhost", client=home) as owner:
        assert owner.post("/login", json=LOGIN).status_code == 200


def test_unknown_members_are_guarded_in_the_same_way(visitor: TestClient) -> None:
    nobody = {"email": "nobody@example.com", "password": "wrong"}
    answers = [visitor.post("/login", json=nobody).status_code for _ in range(6)]
    assert answers == [401] * 5 + [429]


def test_a_good_login_forgives_the_mistakes(asha: TestClient) -> None:
    for _ in range(3):
        for _ in range(4):
            wrong = LOGIN | {"password": "wrong"}
            assert asha.post("/login", json=wrong).status_code == 401
        assert asha.post("/login", json=LOGIN).status_code == 200


@pytest.mark.parametrize(
    "password",
    ["passwordpassword", "sunshinesunshine", "asha-library-2026", "abcabcabcabcabcabc"],
)
def test_an_easy_password_is_refused(asha: TestClient, password: str) -> None:
    joining = ASHA | {"password": password}
    change = {"old_password": SECRET, "new_password": password}
    for answer in (
        asha.post("/members", json=joining),
        asha.put("/me/password", json=change),
    ):
        assert (answer.status_code, answer.json()["code"]) == (422, "password_too_easy")
