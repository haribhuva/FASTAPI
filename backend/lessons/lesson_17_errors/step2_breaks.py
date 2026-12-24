"""Step 2: DO NOT USE IN PRODUCTION. Errors that lie, and errors that tell too much."""

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Bad errors")

BOOKS = {1: "Dune", 2: "Emma"}


def save_loan(book_id: int) -> None:
    """Pretend that the database refuses us."""
    raise ConnectionError(
        "cannot reach postgresql://library:not-a-real-password@10.0.0.5/loans"
    )


@app.get("/books/{book_id}")
def show_book(book_id: int) -> dict[str, str]:
    if book_id not in BOOKS:
        # The mistake: the status is 200, so a program believes that all is well.
        return {"error": "Book not found"}
    return {"title": BOOKS[book_id]}


@app.post("/books/{book_id}/borrow")
def borrow(book_id: int) -> dict[str, str]:
    try:
        if book_id not in BOOKS:
            raise HTTPException(status_code=404, detail="Book not found")
        save_loan(book_id)
    except Exception as error:
        # The mistake: this catches our own 404 too, and shows private details.
        raise HTTPException(status_code=500, detail=str(error)) from error
    return {"message": "Enjoy your book"}
