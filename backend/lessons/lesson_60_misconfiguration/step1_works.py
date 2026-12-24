"""Step 1: comfortable settings for the own computer."""

from fastapi import FastAPI
from fastapi.testclient import TestClient

from lessons.lesson_60_misconfiguration.library import Settings


def make_app(settings: Settings, openapi_url: str | None = "/openapi.json") -> FastAPI:
    app = FastAPI(debug=settings.debug, openapi_url=openapi_url)

    @app.get("/books/{number}")
    def show_book(number: int) -> str:
        titles = ["Dune", "Emma"]
        database_password = "tomato-7-lamp"  # noqa: F841, S105
        return titles[number]

    @app.post("/admin")
    def open_office(password: str) -> str:
        right = password == settings.admin_password.get_secret_value()
        return "welcome" if right else "no"

    return app


if __name__ == "__main__":
    client = TestClient(make_app(Settings(debug=True)))
    print(client.get("/books/0").json())
    print("a page with all routes:", client.get("/docs").status_code)
