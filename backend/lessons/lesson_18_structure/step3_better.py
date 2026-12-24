"""Step 3: open once at the start, close at the end, and share one rule."""

import time
from collections.abc import Iterator
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, FastAPI, HTTPException


def open_catalogue() -> Iterator[dict[int, str]]:
    """Open the catalogue when the app starts, and close it when the app stops."""
    print("opening the catalogue ...")
    time.sleep(1)
    catalogue = {1: "Dune", 2: "Emma"}
    try:
        yield catalogue
    finally:
        catalogue.clear()
        print("the catalogue is closed")


Catalogue = Annotated[dict[int, str], Depends(open_catalogue, scope="lifespan")]


def get_today() -> date:
    return date.today()


def check_open(today: Annotated[date, Depends(get_today)]) -> None:
    """Refuse the request on a Sunday."""
    if today.weekday() == 6:
        raise HTTPException(status_code=409, detail="The library is closed today")


books = APIRouter(prefix="/books", tags=["books"])
loans = APIRouter(prefix="/loans", tags=["loans"], dependencies=[Depends(check_open)])


@books.get("/{book_id}")
def show_book(book_id: int, catalogue: Catalogue) -> dict[str, str]:
    if book_id not in catalogue:
        raise HTTPException(status_code=404, detail="Book not found")
    return {"title": catalogue[book_id]}


@loans.post("/{book_id}")
def borrow(book_id: int) -> dict[str, str]:
    return {"message": f"You borrowed book {book_id}"}


@loans.delete("/{book_id}")
def give_back(book_id: int) -> dict[str, str]:
    return {"message": f"Book {book_id} is back"}


app = FastAPI(title="Right moments")
app.include_router(books)
app.include_router(loans)
