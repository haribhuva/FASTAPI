"""The Smart Library API."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query

app = FastAPI(title="Smart Library")

# Books live in memory for now, so changes are lost when the server stops.
# Part C of the course replaces this dictionary with a database.
BOOKS: dict[int, dict[str, int | str]] = {
    1: {"id": 1, "title": "Dune", "author": "Frank Herbert"},
    2: {"id": 2, "title": "Emma", "author": "Jane Austen"},
    3: {"id": 3, "title": "Kim", "author": "Rudyard Kipling"},
}


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}


@app.get("/books")
def list_books(
    word: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> list[dict[str, int | str]]:
    """Show books whose title contains a word, but never more than 100 at once."""
    found = []
    for book in BOOKS.values():
        if word.lower() in str(book["title"]).lower():
            found.append(book)
    return found[:limit]


@app.get("/books/{book_id}")
def show_book(book_id: Annotated[int, Path(ge=1)]) -> dict[str, int | str]:
    """Show one book."""
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    return BOOKS[book_id]
