"""Step 1: write "find the book" once, and let two functions use it."""

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Sharing work")

BOOKS = {
    1: {"title": "Dune", "pages": 412},
    2: {"title": "Emma", "pages": 474},
}


def get_book(book_id: int) -> dict:
    """Find the book from the path, or answer 404."""
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    return BOOKS[book_id]


@app.get("/books/{book_id}")
def show_book(book: Annotated[dict, Depends(get_book)]) -> dict:
    return book


@app.get("/books/{book_id}/reading-time")
def show_reading_time(book: Annotated[dict, Depends(get_book)]) -> dict[str, int]:
    """Guess the reading time, at 40 pages an hour."""
    return {"hours": round(book["pages"] / 40)}
