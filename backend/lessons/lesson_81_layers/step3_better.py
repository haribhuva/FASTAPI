"""Step 3: the rule lives in one function. The route and the night job call it."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import (
    MOST_LOANS,
    Book,
    CannotLendError,
    Loan,
    make_library,
)


def lend_book(db: Session, book_id: int, member_id: int) -> Book:
    """The service. It knows the rules, and nothing about HTTP.

    It does not commit. Whoever calls it decides what belongs together.
    """
    mine = select(func.count()).where(Loan.member_id == member_id)
    if db.scalar(mine) >= MOST_LOANS:
        raise CannotLendError("too many loans")
    book = db.get(Book, book_id)
    if book is None or book.copies == 0:
        raise CannotLendError("no copy")
    book.copies -= 1
    db.add(Loan(book_id=book_id, member_id=member_id))
    db.flush()
    return book


def make_app(engine: Engine) -> FastAPI:
    app = FastAPI()

    @app.exception_handler(CannotLendError)
    def say_no(request: Request, error: CannotLendError) -> JSONResponse:
        return JSONResponse({"detail": str(error)}, status_code=409)

    @app.post("/loans", status_code=201)
    def lend(book_id: int, member_id: int) -> dict[str, str]:
        with Session(engine) as db:
            book = lend_book(db, book_id, member_id)
            db.commit()
            return {"lent": book.title}

    return app


def lend_at_night(engine: Engine, wishes: list[tuple[int, int]]) -> int:
    lent = 0
    with Session(engine) as db:
        for book_id, member_id in wishes:
            try:
                lend_book(db, book_id, member_id)
                lent += 1
            except CannotLendError as error:
                print(f"book {book_id} for member {member_id}: {error}")
        db.commit()
    return lent


if __name__ == "__main__":
    client = TestClient(make_app(make_library()))
    for book_id in (1, 2, 3):
        answer = client.post("/loans", params={"book_id": book_id, "member_id": 7})
        print(answer.status_code, answer.json())
    print("lent at night:", lend_at_night(make_library(), [(1, 7), (2, 7), (3, 7)]))
