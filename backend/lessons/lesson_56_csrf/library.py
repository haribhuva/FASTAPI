"""An app with a login cookie, and a pretended browser with several open pages."""

from typing import Annotated, Literal

from fastapi import Cookie, FastAPI, Form, HTTPException, Response
from fastapi.testclient import TestClient

OURS = "https://library.example"
EVIL = "https://free-prizes.example"

SameSite = Literal["none", "lax", "strict"]
SessionCookie = Annotated[str | None, Cookie()]


def make_app(same_site: SameSite, change_by_link: bool = True) -> FastAPI:
    app = FastAPI()
    app.state.gifts = []

    @app.post("/login", status_code=204)
    def log_in(response: Response) -> None:
        response.set_cookie("session", "asha", secure=True, samesite=same_site)

    def give(to: str, session: str | None) -> str:
        if session is None:
            raise HTTPException(401, "Please log in")
        app.state.gifts.append(f"{session} gives a book to {to}")
        return "done"

    @app.post("/gifts")
    def give_by_form(to: Annotated[str, Form()], session: SessionCookie = None) -> str:
        return give(to, session)

    if change_by_link:

        @app.get("/gifts/new")
        def give_by_link(to: str, session: SessionCookie = None) -> str:
            """The mistake: a GET that changes something."""
            return give(to, session)

    return app


class Browser:
    """It follows the rules of a real browser for cookies and headers."""

    def __init__(self, app: FastAPI, same_site: SameSite) -> None:
        self.client = TestClient(app, base_url=OURS)
        self.same_site = same_site
        assert self.client.post("/login").status_code == 204

    def go(self, page: str, method: str, path: str, form: dict | None = None) -> int:
        """Somebody on this page clicks on a link, or on the button of a form."""
        foreign = page != OURS
        headers = {"Sec-Fetch-Site": "cross-site" if foreign else "same-origin"}
        if method == "POST":
            headers["Origin"] = page
        # Strict: never from foreign pages. Lax: only if somebody follows a link.
        keep_back = foreign and (
            self.same_site == "strict" or (self.same_site == "lax" and method != "GET")
        )
        if keep_back:
            headers["Cookie"] = ""
        return self.client.request(method, path, data=form, headers=headers).status_code
