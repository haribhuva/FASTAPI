"""Step 3: type hints on the answers, and one address for each question."""

from fastapi import FastAPI

app = FastAPI(title="Smart Library")

BOOKS = [{"id": "1", "title": "Dune", "author": "Frank Herbert"}]


@app.get("/books")
def list_books() -> list[dict[str, str]]:
    """Show every book."""
    return BOOKS


@app.get("/members")
def list_members() -> list[str]:
    """Show every member."""
    return ["Asha", "Ravi"]


@app.get("/members/new")
def list_new_members() -> list[str]:
    """Show members who joined this month."""
    return ["Meera"]


@app.get("/first-author")
def first_author() -> dict[str, str]:
    """Show who wrote the first book."""
    return {"author": BOOKS[0]["author"]}
