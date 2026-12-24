"""Step 1: one engine for the app, and one session for each request."""

from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_31_db_fastapi.models import Base, Book, NewBook, PublicBook

FILE = Path("practice/lesson_31.db")

app = FastAPI(title="Books in a database")


def open_database() -> Iterator[sessionmaker[Session]]:
    """Runs once, when the app starts, and tidies up when it stops."""
    FILE.parent.mkdir(exist_ok=True)
    engine = create_engine(f"sqlite:///{FILE}")
    Base.metadata.create_all(engine)
    yield sessionmaker(engine, expire_on_commit=False)
    engine.dispose()


NewSession = Annotated[sessionmaker[Session], Depends(open_database, scope="lifespan")]


def get_session(new_session: NewSession) -> Iterator[Session]:
    """Give each request a desk of its own."""
    with new_session() as session:
        yield session


Db = Annotated[Session, Depends(get_session)]


@app.post("/books", status_code=201, response_model=PublicBook)
def add_book(new_book: NewBook, db: Db) -> Book:
    book = Book(**new_book.model_dump())
    db.add(book)
    db.commit()
    return book


@app.get("/books", response_model=list[PublicBook])
def list_books(db: Db) -> list[Book]:
    return list(db.scalars(select(Book).order_by(Book.id).limit(100)))


@app.get("/books/{book_id}", response_model=PublicBook)
def show_book(book_id: int, db: Db) -> Book:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book
