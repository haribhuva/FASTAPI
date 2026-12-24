"""Step 1: our own error type, and one place that turns it into an answer."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI(title="Clear errors")

BOOKS = {1: "Dune", 2: "Emma"}


class BookNotFoundError(Exception):
    """There is no book with this number."""


@app.exception_handler(BookNotFoundError)
def answer_book_not_found(request: Request, error: BookNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"code": "book_not_found", "detail": "Book not found"},
    )


def find_title(book_id: int) -> str:
    """Find a title. This function knows nothing about the web."""
    if book_id not in BOOKS:
        raise BookNotFoundError
    return BOOKS[book_id]


@app.get("/books/{book_id}")
def show_book(book_id: int) -> dict[str, str]:
    return {"title": find_title(book_id)}
