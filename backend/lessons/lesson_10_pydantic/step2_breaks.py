"""Step 2: DO NOT USE IN PRODUCTION. The shape is checked, but not the sense."""

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Broken Library")


class NewBook(BaseModel):
    title: str
    author: str
    pages: int
    copies: int = 1


BOOKS: list[NewBook] = []


@app.post("/books", status_code=201)
def add_book(book: NewBook) -> NewBook:
    BOOKS.append(book)
    return book


@app.get("/books/average-pages")
def average_pages() -> dict[str, float]:
    # Adds up all the pages, then divides by the number of books.
    return {"average": sum(book.pages for book in BOOKS) / len(BOOKS)}
