"""Step 1: a short and friendly API. Every row goes out as it is."""

from typing import Annotated, Any

from fastapi import Body, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_69_api_top10.library import Book, Member, ask_service, filled

app = FastAPI()
engine = filled()


def as_dict(row: Member | Book) -> dict[str, Any]:
    return {column.key: getattr(row, column.key) for column in row.__table__.columns}


@app.get("/me")
def show_me() -> dict[str, Any]:
    with Session(engine) as session:
        return as_dict(session.get_one(Member, 1))


@app.patch("/me")
def change_me(changes: Annotated[dict[str, Any], Body()]) -> dict[str, Any]:
    with Session(engine) as session:
        me = session.get_one(Member, 1)
        for name, value in changes.items():
            setattr(me, name, value)
        session.commit()
        return as_dict(me)


@app.get("/v0/members")  # "The old app still needs it. We delete it next month."
def old_list() -> list[dict[str, Any]]:
    with Session(engine) as session:
        return [as_dict(member) for member in session.scalars(select(Member))]


@app.put("/books/{isbn}")
def add_by_number(isbn: str) -> dict[str, Any]:
    facts = ask_service(isbn).json()
    with Session(engine) as session:
        session.merge(Book(isbn=isbn, title=facts["title"], pages=facts["pages"]))
        session.commit()
        return as_dict(session.get_one(Book, isbn))


if __name__ == "__main__":
    client = TestClient(app)
    print(client.patch("/me", json={"name": "Asha B."}).json()["name"])
    print(client.put("/books/978").json())
