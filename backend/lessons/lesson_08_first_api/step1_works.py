"""Step 1: the smallest useful library API."""

from fastapi import FastAPI

app = FastAPI(title="Smart Library")

BOOKS = [
    {"id": "1", "title": "Dune"},
    {"id": "2", "title": "Emma"},
]


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}


@app.get("/books")
def list_books() -> list[dict[str, str]]:
    """Show every book."""
    return BOOKS
