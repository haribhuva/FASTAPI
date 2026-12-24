"""Step 3: one rule, in one place, that a test can control."""

from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Shared rules")

SUNDAY = 6


def get_today() -> date:
    """Return today's date. A test can replace this function."""
    return date.today()


Today = Annotated[date, Depends(get_today)]


def check_open(today: Today) -> None:
    """Refuse the request on a Sunday."""
    if today.weekday() == SUNDAY:
        raise HTTPException(status_code=409, detail="The library is closed today")


ONLY_WHEN_OPEN = [Depends(check_open)]


@app.post("/books/{book_id}/borrow", dependencies=ONLY_WHEN_OPEN)
def borrow(book_id: int, today: Today) -> dict[str, str]:
    return {"message": f"You borrowed book {book_id} on {today}"}


@app.post("/books/{book_id}/renew", dependencies=ONLY_WHEN_OPEN)
def renew(book_id: int) -> dict[str, str]:
    return {"message": f"You may keep book {book_id} longer"}


@app.post("/books/{book_id}/reserve", dependencies=ONLY_WHEN_OPEN)
def reserve(book_id: int) -> dict[str, str]:
    return {"message": f"Book {book_id} is waiting for you"}
