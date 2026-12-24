"""Step 1: the five places where a request can carry information."""

from typing import Annotated

from fastapi import Body, Cookie, FastAPI, Header

app = FastAPI(title="Smart Library")

BOOKS = {1: "Dune", 2: "Emma", 3: "Kim"}


@app.get("/books")
def search_books(word: str = "", limit: int = 10) -> list[str]:
    """Query: narrow down a list."""
    found = []
    for title in BOOKS.values():
        if word.lower() in title.lower():
            found.append(title)
    return found[:limit]


@app.get("/books/{book_id}")
def show_book(book_id: int) -> dict[str, str]:
    """Path: say which book."""
    return {"title": BOOKS[book_id]}


@app.post("/books", status_code=201)
def add_book(title: Annotated[str, Body(embed=True)]) -> dict[str, int]:
    """Body: send new data."""
    new_id = max(BOOKS) + 1
    BOOKS[new_id] = title
    return {"id": new_id}


@app.get("/greeting")
def greet(
    accept_language: Annotated[str, Header()] = "en",
    favourite_shelf: Annotated[str, Cookie()] = "none yet",
) -> dict[str, str]:
    """Header and cookie: facts about the visitor's browser."""
    return {"language": accept_language, "favourite_shelf": favourite_shelf}
