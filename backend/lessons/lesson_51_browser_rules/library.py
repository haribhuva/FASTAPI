"""A tiny library API with one private page, and a pretended browser."""

from fastapi import FastAPI, Request
from fastapi.testclient import TestClient

FRONTEND = "http://localhost:5173"
STRANGER = "https://free-prizes.example"


def make_app() -> FastAPI:
    app = FastAPI()

    @app.get("/my-loans")
    def my_loans(request: Request) -> list[str]:
        return ["Dune"] if "session" in request.cookies else []

    @app.get("/books")
    def list_books() -> list[dict[str, str | int]]:
        return [
            {"id": n, "title": f"The long story of book {n}", "author": "Asha Rao"}
            for n in range(1, 101)
        ]

    @app.post("/forgotten-password")
    def forgotten_password(request: Request) -> dict[str, str]:
        return {"mail": f"Click here: {request.base_url}new-password?code=4711"}

    return app


def may_page_read(app: FastAPI, page: str, path: str = "/my-loans") -> bool:
    """Decide like a browser: may a script on this page read the answer?"""
    client = TestClient(app, cookies={"session": "ashas-session"})
    headers = client.get(path, headers={"Origin": page}).headers
    allowed = headers.get("access-control-allow-origin")
    with_cookies = headers.get("access-control-allow-credentials") == "true"
    return allowed == page and with_cookies
