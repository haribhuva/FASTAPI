"""The Smart Library API."""

from typing import Annotated

from fastapi import Depends, FastAPI, Path, Query
from pydantic import BaseModel, ConfigDict, Field

from app.errors import BookNotFoundError, MemberNotFoundError, add_error_handlers
from app.settings import get_settings

settings = get_settings()
app = FastAPI(title="Smart Library")
add_error_handlers(app)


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


class NewMember(BaseModel):
    """What a visitor may send to join."""

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: Annotated[str, Field(min_length=1, max_length=100)]
    email: Annotated[str, Field(min_length=3, max_length=254)]


class StoredMember(NewMember):
    """What the library keeps. Never send this to a visitor."""

    id: int


class PublicMember(BaseModel):
    """What everybody may see about a member."""

    id: int
    name: str


# Books live in memory for now, so changes are lost when the server stops.
# Part C of the course replaces this dictionary with a database.
BOOKS: dict[int, Book] = {
    1: Book(id=1, title="Dune", author="Frank Herbert", pages=412),
    2: Book(id=2, title="Emma", author="Jane Austen", pages=474, copies=2),
    3: Book(id=3, title="Kim", author="Rudyard Kipling", pages=368),
}

MEMBERS: dict[int, StoredMember] = {}


def get_book(book_id: Annotated[int, Path(ge=1)]) -> Book:
    """Find the book named in the path, or answer 404."""
    if book_id not in BOOKS:
        raise BookNotFoundError
    return BOOKS[book_id]


def get_member(member_id: Annotated[int, Path(ge=1)]) -> StoredMember:
    """Find the member named in the path, or answer 404."""
    if member_id not in MEMBERS:
        raise MemberNotFoundError
    return MEMBERS[member_id]


AskedBook = Annotated[Book, Depends(get_book)]
AskedMember = Annotated[StoredMember, Depends(get_member)]


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}


@app.get("/books")
def list_books(
    word: Annotated[str, Query(max_length=100)] = "",
    limit: Annotated[int, Query(ge=1, le=settings.max_books_per_page)] = 10,
) -> list[Book]:
    """Show books whose title contains a word, up to the highest limit."""
    found = []
    for book in BOOKS.values():
        if word.lower() in book.title.lower():
            found.append(book)
    return found[:limit]


@app.get("/books/{book_id}")
def show_book(book: AskedBook) -> Book:
    """Show one book."""
    return book


@app.put("/books/{book_id}")
def replace_book(book: AskedBook, new_facts: NewBook) -> Book:
    """Replace all the facts of one book. Its number stays the same."""
    changed = Book(id=book.id, **new_facts.model_dump())
    BOOKS[book.id] = changed
    return changed


@app.post("/books", status_code=201)
def add_book(new_book: NewBook) -> Book:
    """Add a book, and give it the next free number."""
    book_id = max(BOOKS, default=0) + 1
    book = Book(id=book_id, **new_book.model_dump())
    BOOKS[book_id] = book
    return book


@app.post("/members", status_code=201, response_model=PublicMember)
def join(new_member: NewMember) -> StoredMember:
    """Join the library."""
    member_id = max(MEMBERS, default=0) + 1
    member = StoredMember(id=member_id, **new_member.model_dump())
    MEMBERS[member_id] = member
    return member


@app.get("/members/{member_id}", response_model=PublicMember)
def show_member(member: AskedMember) -> StoredMember:
    """Show a member's public facts."""
    return member
