"""These tests check the claims of lesson 56."""

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_56_csrf.library import EVIL, OURS, Browser, SameSite, make_app
from lessons.lesson_56_csrf.step3_better import safe_app

EVE = {"to": "eve"}
LINK = "/gifts/new?to=eve"


@pytest.mark.parametrize(
    ("same_site", "form", "link"),
    [("none", 200, 200), ("lax", 401, 200), ("strict", 401, 401)],
)
def test_what_a_foreign_page_can_do(same_site: SameSite, form: int, link: int) -> None:
    asha = Browser(make_app(same_site), same_site)
    assert asha.go(EVIL, "POST", "/gifts", EVE) == form
    assert asha.go(EVIL, "GET", LINK) == link


def test_the_safe_app_listens_only_to_our_page() -> None:
    app = safe_app()
    asha = Browser(app, "lax")
    assert asha.go(OURS, "POST", "/gifts", {"to": "ben"}) == 200
    assert asha.go(EVIL, "POST", "/gifts", EVE) == 403
    assert asha.go(EVIL, "GET", LINK) == 404
    assert app.state.gifts == ["asha gives a book to ben"]


@pytest.mark.parametrize(
    "headers",
    [
        {"Origin": "null"},
        {"Origin": "https://evil.library.example"},
        {"Origin": "https://library.example.evil.example"},
        {"Origin": "http://library.example", "Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
    ],
)
def test_strange_origins_are_refused(headers: dict[str, str]) -> None:
    client = TestClient(safe_app(), base_url=OURS)
    assert client.post("/login", headers=headers).status_code == 403


def test_a_program_without_a_browser_gets_in() -> None:
    assert TestClient(safe_app(), base_url=OURS).post("/login").status_code == 204
