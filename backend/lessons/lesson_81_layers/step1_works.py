"""Step 1: everything in the route. For a small app, this is good."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from sqlalchemy import Engine, func, select
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import MOST_LOANS, Book, Loan, make_library


def make_app(engine: Engine) -> FastAPI:
    app = FastAPI()

    @app.post("/loans", status_code=201)
    def lend(book_id: int, member_id: int) -> dict[str, str]:
        with Session(engine) as db:
            mine = select(func.count()).where(Loan.member_id == member_id)
            if db.scalar(mine) >= MOST_LOANS:
                raise HTTPException(409, "too many loans")
            book = db.get(Book, book_id)
            if book is None or book.copies == 0:
                raise HTTPException(409, "no copy")
            book.copies -= 1
            db.add(Loan(book_id=book_id, member_id=member_id))
            db.commit()
            return {"lent": book.title}

    return app


if __name__ == "__main__":
    client = TestClient(make_app(make_library()))
    for book_id in (1, 2, 3):
        answer = client.post("/loans", params={"book_id": book_id, "member_id": 7})
        print(answer.status_code, answer.json())
