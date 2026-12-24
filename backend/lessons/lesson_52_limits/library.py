"""An app that accepts reviews, and a clock that a test can move."""

from fastapi import FastAPI
from pydantic import BaseModel


class Review(BaseModel):
    text: str


def make_app(max_body_size: int | None = None) -> FastAPI:
    app = FastAPI(max_body_size=max_body_size)

    @app.post("/reviews")
    def add_review(review: Review) -> dict[str, int]:
        return {"letters": len(review.text)}

    @app.get("/books")
    def list_books() -> list[str]:
        return ["Dune"]

    return app


class Clock:
    """A clock that stands still until somebody moves it."""

    def __init__(self) -> None:
        self.now = 1_000.0

    def __call__(self) -> float:
        return self.now

    def move(self, seconds: float) -> None:
        self.now += seconds
