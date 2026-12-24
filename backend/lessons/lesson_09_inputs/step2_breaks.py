"""Step 2: DO NOT USE IN PRODUCTION. Inputs in the wrong place, with no limits."""

from fastapi import FastAPI

app = FastAPI(title="Broken Library")

# Makes 100,000 books, with the numbers 1 to 100,000.
BOOKS = {}
for number in range(1, 100_001):
    BOOKS[number] = f"Book {number}"


@app.get("/books/{book_id}")
def show_book(book_id: int) -> dict[str, str]:
    return {"title": BOOKS[book_id]}


@app.get("/books/newest")  # The mistake: the address above catches this first.
def newest_book() -> dict[str, str]:
    return {"title": BOOKS[len(BOOKS)]}


@app.get("/books")
def list_books(limit: int = 10) -> list[str]:
    return list(BOOKS.values())[:limit]  # The mistake: no highest limit.


@app.get("/login")  # The mistake: a password in the address is written in logs.
def login(name: str, password: str) -> dict[str, bool]:
    return {"welcome": name == "asha" and password == "not-a-real-password"}
