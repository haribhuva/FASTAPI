"""These tests check the claims of lesson 54."""

import warnings

import jwt
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_54_sessions_jwt.library import KEY, Sessions, make_jwt
from lessons.lesson_54_sessions_jwt.step2_breaks import (
    guess_key,
    pack,
    read,
    read_jwt_without_key,
)
from lessons.lesson_54_sessions_jwt.step3_better import app, who_signed


def test_an_unsigned_paper_can_be_changed() -> None:
    assert read(pack(read(pack({"member": "1"})) | {"member": "2"}))["member"] == "2"


def test_everybody_can_read_a_jwt() -> None:
    assert read_jwt_without_key(make_jwt(1))["sub"] == "1"


def test_a_weak_key_is_guessed_and_a_strong_one_is_not() -> None:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert guess_key(make_jwt(1, key="changeme")) == "changeme"
        assert guess_key(make_jwt(1)) is None


def test_a_session_ends_at_logout_and_a_jwt_does_not() -> None:
    sessions = Sessions()
    session, signed = sessions.start(1), make_jwt(1)
    sessions.end(session)
    assert sessions.who(session) is None
    assert who_signed(signed) == 1


@pytest.mark.parametrize(
    "claims",
    [
        {"sub": "1", "iss": "smart-library"},  # never ends
        {"sub": "1", "iss": "another-app", "exp": 9_999_999_999},
        {"sub": "1", "iss": "smart-library", "exp": 1},
        {"sub": "Asha", "iss": "smart-library", "exp": 9_999_999_999},
    ],
)
def test_a_paper_with_a_mistake_is_refused(claims: dict) -> None:
    assert who_signed(jwt.encode(claims, KEY, algorithm="HS256")) is None


def test_a_paper_without_a_signature_is_refused() -> None:
    claims = {"sub": "1", "iss": "smart-library", "exp": 9_999_999_999}
    assert who_signed(jwt.encode(claims, None, algorithm="none")) is None


def test_the_whole_way_with_a_cookie() -> None:
    browser = TestClient(app, base_url="https://localhost")
    assert browser.get("/me").status_code == 401
    cookie = browser.post("/login/2").headers["set-cookie"]
    assert {"HttpOnly", "Secure", "SameSite=lax"} <= set(cookie.split("; "))
    token = browser.cookies["library_session"]
    assert browser.get("/me").json() == "Ben"
    browser.post("/logout")
    stolen = {"Cookie": f"library_session={token}"}
    assert browser.get("/me", headers=stolen).status_code == 401
