"""The Smart Library API. This file joins the parts."""

from fastapi import FastAPI

from app import books, loans, members, reviews
from app.errors import add_error_handlers
from app.request_facts import RequestFacts, set_up_logs

set_up_logs()
app = FastAPI(title="Smart Library")
add_error_handlers(app)
app.add_middleware(RequestFacts)
app.include_router(books.router)
app.include_router(reviews.router)
app.include_router(members.router)
app.include_router(loans.router)


@app.get("/")
def welcome() -> dict[str, str]:
    """Say hello, so that visitors know the library is open."""
    return {"message": "Welcome to the Smart Library"}
