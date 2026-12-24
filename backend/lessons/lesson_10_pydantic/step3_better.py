"""Step 3: rules about the values, and no unknown fields."""

from typing import Annotated

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field, field_validator

app = FastAPI(title="Smart Library")


class NewBook(BaseModel):
    """What a librarian must send to add a book."""

    # A misspelled field is refused, so that it cannot be lost quietly.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    title: Annotated[str, Field(min_length=1, max_length=200)]
    author: Annotated[str, Field(min_length=1, max_length=100)]
    pages: Annotated[int, Field(ge=1, le=20_000)]
    copies: Annotated[int, Field(ge=1, le=1_000)] = 1
    isbn: str

    @field_validator("isbn")
    @classmethod
    def check_isbn(cls, value: str) -> str:
        """Check the ISBN-13 control digit, which catches most typing mistakes."""
        digits = value.replace("-", "").replace(" ", "")
        if len(digits) != 13 or not (digits.isascii() and digits.isdigit()):
            raise ValueError("an ISBN must have 13 digits")
        # You do not need to learn this sum. Each digit counts once or three times.
        total = 0
        for place, digit in enumerate(digits):
            weight = 1 if place % 2 == 0 else 3
            total = total + weight * int(digit)
        if total % 10 != 0:
            raise ValueError("this ISBN has a typing mistake")
        return digits


BOOKS: list[NewBook] = []


@app.post("/books", status_code=201)
def add_book(book: NewBook) -> NewBook:
    """Add a book that follows all our rules."""
    BOOKS.append(book)
    return book
