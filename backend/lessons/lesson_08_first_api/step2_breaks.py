"""Step 2: DO NOT USE IN PRODUCTION. Three mistakes in a small API."""

# ruff: noqa: ANN201 - the missing type hints are one of the mistakes.
from fastapi import FastAPI

app = FastAPI(title="Broken Library")

BOOKS = [{"id": "1", "title": "Dune"}]


@app.get("/books")
def list_books():
    BOOKS.copy()  # The mistake: the answer is never returned.


@app.get("/members")
def list_members():
    return ["Asha", "Ravi"]


@app.get("/members")  # The mistake: this address is already taken.
def list_new_members():
    return ["Meera"]


@app.get("/first-author")
def first_author():
    return BOOKS[0]["author"]  # The mistake: our books have no author.
