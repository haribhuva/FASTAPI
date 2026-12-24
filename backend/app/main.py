"""The Smart Library API."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Query
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Smart Library")


class NewBook(BaseModel):
    """What a librarian must send to add a book."""

    # A misspelled field is refused, so that it cannot be lost quietly.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(ge=1, le=20_000)]
    copies: Annotated[int, Field(ge=1, le=1_000)] = 1


class Book(NewBook):
    """A book on our shelves. The library chooses its number."""

    id: int


# Books live in memory for now, so changes are lost when the server stops.
# Part C of the course replaces this dictionary with a database.
BOOKS: dict[int, Book] = {
    1: Book(id=1, title="Dune", author="Frank Herbert", pages=412),
    2: Book(id=2, title="Emma", author="Jane Austen", pages=474, copies=2),
    3: Book(id=3, title="Kim", author="Rudyard Kipling", pages=368),
}


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}


@app.get("/books")
def list_books(
    word: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
) -> list[Book]:
    """Show books whose title contains a word, but never more than 100 at once."""
    found = []
    for book in BOOKS.values():
        if word.lower() in book.title.lower():
            found.append(book)
    return found[:limit]


@app.get("/books/{book_id}")
def show_book(book_id: Annotated[int, Path(ge=1)]) -> Book:
    """Show one book."""
    if book_id not in BOOKS:
        raise HTTPException(status_code=404, detail="Book not found")
    return BOOKS[book_id]


@app.post("/books", status_code=201)
def add_book(new_book: NewBook) -> Book:
    """Add a book, and give it the next free number."""
    book_id = max(BOOKS, default=0) + 1
    book = Book(id=book_id, **new_book.model_dump())
    BOOKS[book_id] = book
    return book
