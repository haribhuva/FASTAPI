"""The small app that this lesson tests. Its fees depend on the date."""

from datetime import date
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException

app = FastAPI(title="Loans")

FEE_FOR_EACH_DAY = 5
HIGHEST_FEE = 100


class LoanStore:
    """Keeps the day on which each book must come back."""

    def __init__(self) -> None:
        self.due: dict[int, date] = {}


def late_fee(due: date, today: date) -> int:
    """Return the fee in cents. It never grows above the highest fee."""
    days_late = (today - due).days
    if days_late <= 0:
        return 0
    return min(days_late * FEE_FOR_EACH_DAY, HIGHEST_FEE)


def get_today() -> date:
    return date.today()


STORE = LoanStore()


def get_store() -> LoanStore:
    return STORE


Today = Annotated[date, Depends(get_today)]
Store = Annotated[LoanStore, Depends(get_store)]


@app.put("/loans/{book_id}")
async def lend(book_id: int, due: date, store: Store) -> dict[str, date]:
    store.due[book_id] = due
    return {"due": due}


@app.get("/loans/{book_id}/fee")
async def show_fee(book_id: int, store: Store, today: Today) -> dict[str, int]:
    if book_id not in store.due:
        raise HTTPException(status_code=404, detail="This book is not lent")
    return {"cents": late_fee(store.due[book_id], today)}
