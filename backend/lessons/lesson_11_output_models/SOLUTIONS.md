# Lesson 11: Solutions

## Easy

| Send | Keep | See |
|---|---|---|
| The book's number | The loan's number | The loan's number |
| | The member's number | The book's number |
| | The book's number | The due date |
| | The due date | |
| | The private note | |

The member does not send a due date. If they could, they would choose the year 3000. In a real app, they would not send
their own number either, because they could write somebody else's. Until Part D teaches us who is asking, we accept it.

## Medium

```python
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict

app = FastAPI(title="Loans")


class NewLoan(BaseModel):
    model_config = ConfigDict(extra="forbid")

    member_id: int
    book_id: int


class StoredLoan(NewLoan):
    id: int
    due: str
    note: str


class PublicLoan(BaseModel):
    id: int
    book_id: int
    due: str


LOANS: list[StoredLoan] = []


@app.post("/loans", status_code=201, response_model=PublicLoan)
def borrow(new_loan: NewLoan) -> StoredLoan:
    loan = StoredLoan(
        id=len(LOANS) + 1,
        due="2026-12-31",
        note="none",
        **new_loan.model_dump(),
    )
    LOANS.append(loan)
    return loan


@app.get("/loans", response_model=list[PublicLoan])
def list_loans() -> list[StoredLoan]:
    return LOANS
```

`StoredLoan` starts from `NewLoan`, because we keep everything that was sent. `PublicLoan` starts from **nothing**. If it
started from `StoredLoan`, every private field would come with it.

## Hard

```python
from fastapi.testclient import TestClient

from lessons.lesson_11_output_models.my_loans import app

client = TestClient(app)


def test_a_loan_shows_only_public_facts() -> None:
    answer = client.post("/loans", json={"member_id": 1, "book_id": 7}).json()
    assert set(answer) == {"id", "book_id", "due"}
```

1. Checking that `"note"` is missing guards only against the leak you already thought of. Checking the exact set guards
   against every field that anybody adds later.
2. The test still passes, because the new field is only in the stored model. (If you forget to give it a value in `borrow`, you see a `ValidationError` instead.)
3. The test fails, and shows `fine_history` as an extra item. If you really want to show a new field, you must change the
   test too. That is the moment to ask, "should everybody see this?"

## Quiz

1. If you forget something in an allow list, it stays hidden. If you forget something in a list of forbidden things, it
   leaks.
2. A visitor sends extra fields, such as `is_librarian`, and the app saves them because the model accepts them.
3. The `response_model`.
4. No. It hides the value when it is printed, but the real password is still there.
5. They could choose a number that belongs to somebody else, and replace or confuse that record.
