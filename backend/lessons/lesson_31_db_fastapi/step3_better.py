"""Step 3: save first, then answer. And a clear answer when the table says no."""

from typing import Annotated

from fastapi import FastAPI, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from lessons.lesson_31_db_fastapi.models import Book, NewBook, PublicBook
from lessons.lesson_31_db_fastapi.step1_works import Db

# The largest number that fits into a normal INTEGER column of PostgreSQL.
LARGEST_ID = 2_147_483_647

BookId = Annotated[int, Path(ge=1, le=LARGEST_ID)]

app = FastAPI(title="Books in a database")


@app.post("/books", status_code=201, response_model=PublicBook)
def add_book(new_book: NewBook, db: Db) -> Book:
    book = Book(**new_book.model_dump())
    db.add(book)
    try:
        db.commit()
    except IntegrityError as error:
        raise HTTPException(409, "This title is on the shelf already") from error
    return book


@app.get("/books", response_model=list[PublicBook])
def list_books(db: Db) -> list[Book]:
    return list(db.scalars(select(Book).order_by(Book.id).limit(100)))


@app.get("/books/{book_id}", response_model=PublicBook)
def show_book(book_id: BookId, db: Db) -> Book:
    book = db.get(Book, book_id)
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book
