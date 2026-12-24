"""Step 2: DO NOT USE IN PRODUCTION. The same rule is copied into each function."""

from datetime import date

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Copied rules")

SUNDAY = 6


@app.post("/books/{book_id}/borrow")
def borrow(book_id: int) -> dict[str, str]:
    if date.today().weekday() == SUNDAY:
        raise HTTPException(status_code=409, detail="The library is closed today")
    return {"message": f"You have borrowed book {book_id}"}


@app.post("/books/{book_id}/renew")
def renew(book_id: int) -> dict[str, str]:
    if date.today().weekday() == SUNDAY:
        raise HTTPException(status_code=409, detail="The library is closed today")
    return {"message": f"You may keep book {book_id} longer"}


@app.post("/books/{book_id}/reserve")
def reserve(book_id: int) -> dict[str, str]:
    # The mistake: this was written later, and somebody forgot to copy the rule.
    return {"message": f"Book {book_id} is waiting for you"}
