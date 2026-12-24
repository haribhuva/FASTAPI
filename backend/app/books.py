"""Everything about books."""

import threading
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field

from app.errors import BookNotFoundError
from app.settings import get_settings

settings = get_settings()
books_lock = threading.Lock()
router = APIRouter(prefix="/books", tags=["books"])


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


def get_book(book_id: Annotated[int, Path(ge=1)]) -> Book:
    """Find the book named in the path, or answer 404."""
    if book_id not in BOOKS:
        raise BookNotFoundError
    return BOOKS[book_id]


AskedBook = Annotated[Book, Depends(get_book)]


@router.get("")
def list_books(
    word: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
) -> list[Book]:
    """Show books whose title contains a word, up to the highest limit."""
    # A copy, because another visitor may add a book while we look.
    with books_lock:
        books = list(BOOKS.values())
    found = []
    for book in books:
        if word.lower() in book.title.lower():
            found.append(book)
    return found[:limit]


@router.get("/{book_id}")
def show_book(book: AskedBook) -> Book:
    """Show one book."""
    return book


@router.put("/{book_id}")
def replace_book(book: AskedBook, new_facts: NewBook) -> Book:
    """Replace all the facts of one book. Its number stays the same."""
    changed = Book(id=book.id, **new_facts.model_dump())
    BOOKS[book.id] = changed
    return changed


@router.post("", status_code=201)
def add_book(new_book: NewBook) -> Book:
    """Add a book, and give it the next free number."""
    # Two requests at once must not get the same number.
    with books_lock:
        book_id = max(BOOKS, default=0) + 1
        book = Book(id=book_id, **new_book.model_dump())
        BOOKS[book_id] = book
    return book
