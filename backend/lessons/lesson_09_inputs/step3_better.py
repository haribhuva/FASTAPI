"""Step 3: fixed addresses first, clear limits, and secrets in the body."""

from typing import Annotated

from fastapi import Body, FastAPI, HTTPException, Path, Query

app = FastAPI(title="Smart Library")

# Makes 100,000 books, with the numbers 1 to 100,000.
BOOKS = {}
for number in range(1, 100_001):
    BOOKS[number] = f"Book {number}"


@app.get("/books/newest")
def newest_book() -> dict[str, str]:
    """Show the newest book. This must come before /books/{book_id}."""
    return {"title": BOOKS[len(BOOKS)]}


@app.get("/books/{book_id}")
def show_book(book_id: Annotated[int, Path(ge=1)]) -> dict[str, str]:
    """Show one book, or say clearly that we do not have it."""
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"title": BOOKS[book_id]}


@app.get("/books")
def list_books(limit: Annotated[int, Query(ge=1, le=100)] = 10) -> list[str]:
    """Show some books, but never more than 100 at once."""
    return list(BOOKS.values())[:limit]


@app.post("/login")
def login(
    name: Annotated[str, Body()], password: Annotated[str, Body()]
) -> dict[str, bool]:
    """Take the password from the body, so that it stays out of the logs."""
    return {"welcome": name == "asha" and password == "not-a-real-password"}
