"""Everything about books."""

import re
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, TypeAdapter
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import undefer

from app.cache import AppCache
from app.database import Db
from app.errors import BookIsLentError, BookNotFoundError
from app.jobs import add_job
from app.login import Librarian
from app.meaning import AppEmbedder
from app.models import LARGEST_ID, Book, Review
from app.passages import nearest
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
    # What the book is about. "Ask the Librarian" reads it (lesson 92).
    about: Annotated[str, Field(max_length=10_000)] = ""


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


class BookPage(PublicBook):
    """One book with everything. In a list, the texts would be too long."""

    about: str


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
    book = db.get(Book, book_id, options=[undefer(Book.about)])
    if book is None:
        raise BookNotFoundError
    return book


AskedBook = Annotated[Book, Depends(get_book)]


THREE_LETTERS = re.compile(r"[^\W_]{3}")


def can_be_found(word: str) -> str:
    """The index knows groups of three letters. Without one, we would read all books."""
    if word and not THREE_LETTERS.search(word):
        raise ValueError("a word needs at least three letters or digits in a row")
    return word


@router.get("", response_model=list[PublicBook])
def list_books(
    db: Db,
    word: Annotated[str, Query(max_length=100), AfterValidator(can_be_found)] = "",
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


class SimilarBook(BaseModel):
    """A book that fits a description. 1 would be exactly the same meaning."""

    id: int
    title: str
    author: str
    similarity: float


@router.get("/by-meaning", response_model=list[SimilarBook])
def find_by_meaning(
    text: Annotated[str, Query(min_length=3, max_length=300)],
    db: Db,
    embedder: AppEmbedder,
) -> list[SimilarBook]:
    """Find books about something, even if their titles do not say it (lesson 90)."""
    # The slow part comes first. Until now, the session has no connection.
    meaning = embedder.question(text)
    best: dict[int, SimilarBook] = {}
    # A book may have several passages. Only its best one counts.
    for found in nearest(db, embedder, meaning, most=50):
        book = SimilarBook(
            id=found.book_id,
            title=found.title,
            author=found.author,
            similarity=round(found.similarity, 3),
        )
        best.setdefault(found.book_id, book)
    return list(best.values())[:10]


@router.get("/{book_id}", response_model=BookPage)
def show_book(book: AskedBook) -> Book:
    """Show one book."""
    return book


@router.put("/{book_id}", response_model=BookPage)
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
    # A worker makes its passages new, so that it is found by its new text.
    add_job(db, "read_book", {"book_id": book.id})
    db.commit()
    cache.forget(BEST_BOOKS)
    return book


@router.post("", status_code=201, response_model=BookPage)
def add_book(librarian: Librarian, new_book: NewBook, db: Db) -> Book:
    """Add a book. The database chooses its number."""
    book = Book(**new_book.model_dump())
    db.add(book)
    db.flush()  # now it has its number
    add_job(db, "read_book", {"book_id": book.id})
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
