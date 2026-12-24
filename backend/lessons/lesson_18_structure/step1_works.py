"""Step 1: two routers, each with its own subject, and one app that joins them."""

from fastapi import APIRouter, FastAPI

# In a real project, each router has a file of its own.
books = APIRouter(prefix="/books", tags=["books"])
members = APIRouter(prefix="/members", tags=["members"])


@books.get("")
def list_books() -> list[str]:
    return ["Dune", "Emma"]


@books.get("/{book_id}")
def show_book(book_id: int) -> dict[str, int]:
    return {"book": book_id}


@members.get("/{member_id}")
def show_member(member_id: int) -> dict[str, int]:
    return {"member": member_id}


app = FastAPI(title="Two subjects")
app.include_router(books)
app.include_router(members)
