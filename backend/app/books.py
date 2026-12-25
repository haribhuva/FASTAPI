"""Everything about books."""

from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from pydantic import BaseModel, ConfigDict, Field, TypeAdapter
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from app.cache import AppCache
from app.database import Db
from app.errors import BookIsLentError, BookNotFoundError
from app.login import Librarian
from app.models import LARGEST_ID, Book, Review
from app.settings import get_settings

settings = get_settings()
router = APIRouter(prefix="/books", tags=["books"])


class BookFacts(BaseModel):
    """What a librarian may correct later. The copies change through loans."""

    # A misspelled field is refused, so that it cannot be lost quietly.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(ge=1, le=20_000)]


class NewBook(BookFacts):
    """What a librarian must send to add a book."""

    copies: Annotated[int, Field(ge=1, le=1_000)] = 1


class PublicBook(BaseModel):
    """What everybody may see about a book."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    pages: int
    copies: int


class BestBook(BaseModel):
    """A book that readers love."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    stars: float
    reviews: int


# If BestBook ever changes, change this name too. Then nobody reads old answers.
BEST_BOOKS = "best_books:1"
BEST_BOOKS_SECONDS = 60
BEST_BOOKS_KIND = TypeAdapter(list[BestBook])
# One friend with five stars does not make the best book.
ENOUGH_REVIEWS = 3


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
    after: Annotated[int, Query(ge=0, le=LARGEST_ID)] = 0,
) -> list[Book]:
    """Show books whose title contains a word.

    For the next page, send the number of the last book as "after" (lesson 44).
    """
    question = select(Book).where(Book.id > after).order_by(Book.id).limit(limit)
    if word:
        # autoescape: a % from a visitor is only a %, and not "anything".
        question = question.where(Book.title.icontains(word, autoescape=True))
    return list(db.scalars(question))


# This must stand above "/{book_id}". Otherwise "best" would be read as a number.
@router.get("/best", response_model=list[BestBook])
def list_best_books(response: Response, db: Db, cache: AppCache) -> list[BestBook]:
    """The ten books with the most stars. They may be a little old."""
    # Everybody sees the same list, so a browser may keep it for a while (lesson 73).
    response.headers["Cache-Control"] = "public, max-age=30"

    def ask() -> list[BestBook]:
        stars = func.avg(Review.stars)
        question = (
            select(
                Book.id,
                Book.title,
                Book.author,
                func.round(stars, 2).label("stars"),
                func.count().label("reviews"),
            )
            .join(Review, Review.book_id == Book.id)
            .group_by(Book.id)
            .having(func.count() >= ENOUGH_REVIEWS)
            .order_by(stars.desc(), func.count().desc(), Book.id)
            .limit(10)
        )
        return BEST_BOOKS_KIND.validate_python(db.execute(question).all())

    return cache.get_or_make(BEST_BOOKS, BEST_BOOKS_SECONDS, BEST_BOOKS_KIND, ask)


@router.get("/{book_id}", response_model=PublicBook)
def show_book(book: AskedBook) -> Book:
    """Show one book."""
    return book


@router.put("/{book_id}", response_model=PublicBook)
def replace_book(
    librarian: Librarian,
    book: AskedBook,
    new_facts: BookFacts,
    db: Db,
    cache: AppCache,
) -> Book:
    """Replace all the facts of one book. Its number and its copies stay the same."""
    for name, value in new_facts.model_dump().items():
        setattr(book, name, value)
    db.commit()
    cache.forget(BEST_BOOKS)
    return book


@router.post("", status_code=201, response_model=PublicBook)
def add_book(librarian: Librarian, new_book: NewBook, db: Db) -> Book:
    """Add a book. The database chooses its number."""
    book = Book(**new_book.model_dump())
    db.add(book)
    db.commit()
    return book


@router.delete("/{book_id}", status_code=204)
def remove_book(librarian: Librarian, book: AskedBook, db: Db, cache: AppCache) -> None:
    """Delete a book with its reviews, but only if nobody has it."""
    db.delete(book)
    try:
        db.commit()
    except IntegrityError as error:
        raise BookIsLentError from error
    cache.forget(BEST_BOOKS)
