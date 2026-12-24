"""Step 1: describe a book once, and let Pydantic check every new one."""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Smart Library")


class NewBook(BaseModel):
    title: str
    author: str
    pages: int
    copies: int = 1


BOOKS: list[NewBook] = []


@app.post("/books", status_code=201)
def add_book(book: NewBook) -> NewBook:
    """Add a book. It has already been checked when we receive it."""
    BOOKS.append(book)
    return book
