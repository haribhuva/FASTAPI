"""The Smart Library API. This file joins the parts."""

from fastapi import FastAPI

from app import books, members
from app.errors import add_error_handlers

app = FastAPI(title="Smart Library")
add_error_handlers(app)
app.include_router(books.router)
app.include_router(members.router)


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}
