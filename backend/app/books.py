"""Everything about books."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import select

from app.database import Db
from app.errors import BookNotFoundError
from app.models import LARGEST_ID, Book
from app.settings import get_settings

settings = get_settings()
router = APIRouter(prefix="/books", tags=["books"])


class NewBook(BaseModel):
    """What a librarian must send to add a book."""

    # A misspelled field is refused, so that it cannot be lost quietly.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(ge=1, le=20_000)]
    copies: Annotated[int, Field(ge=1, le=1_000)] = 1


class PublicBook(BaseModel):
    """What everybody may see about a book."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    pages: int
    copies: int


def get_book(book_id: Annotated[int, Path(ge=1, le=LARGEST_ID)], db: Db) -> Book:
    """Find the book named in the path, or answer 404."""
    book = db.get(Book, book_id)
    if book is None:
        raise BookNotFoundError
    return book


AskedBook = Annotated[Book, Depends(get_book)]


@router.get("", response_model=list[PublicBook])
def list_books(
    db: Db,
    word: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
) -> list[Book]:
    """Show books whose title contains a word, up to the highest limit."""
    question = select(Book).order_by(Book.id).limit(limit)
    if word:
        # autoescape: a % from a visitor is only a %, and not "anything".
        question = question.where(Book.title.icontains(word, autoescape=True))
    return list(db.scalars(question))


@router.get("/{book_id}", response_model=PublicBook)
def show_book(book: AskedBook) -> Book:
    """Show one book."""
    return book


@router.put("/{book_id}", response_model=PublicBook)
def replace_book(book: AskedBook, new_facts: NewBook, db: Db) -> Book:
    """Replace all the facts of one book. Its number stays the same."""
    for name, value in new_facts.model_dump().items():
        setattr(book, name, value)
    db.commit()
    return book


@router.post("", status_code=201, response_model=PublicBook)
def add_book(new_book: NewBook, db: Db) -> Book:
    """Add a book. The database chooses its number."""
    book = Book(**new_book.model_dump())
    db.add(book)
    db.commit()
    return book
