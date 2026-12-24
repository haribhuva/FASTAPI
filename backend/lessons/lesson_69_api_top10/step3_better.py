"""Step 3: own models for the way in and out, and no blind trust in others."""

from typing import Annotated

import httpx2
from fastapi import FastAPI, HTTPException, Path
from fastapi.testclient import TestClient
from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.orm import Session

from lessons.lesson_69_api_top10.library import Book, Member, ask_service, filled

app = FastAPI()
engine = filled()

Title = Annotated[str, Field(min_length=1, max_length=200)]
Pages = Annotated[int, Field(ge=1, le=20_000)]


class PublicMe(BaseModel):
    """What goes out. A new column in the table does not appear here by itself."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ChangeMe(BaseModel):
    """What may come in. Everything else is refused."""

    model_config = ConfigDict(extra="forbid")

    name: Annotated[str, Field(min_length=1, max_length=100)]


class BookFacts(BaseModel):
    """What we take from the other service. We ignore what we do not need."""

    model_config = ConfigDict(from_attributes=True)

    title: Title
    pages: Pages


@app.get("/me", response_model=PublicMe)
def show_me() -> Member:
    with Session(engine) as session:
        return session.get_one(Member, 1)


@app.patch("/me", response_model=PublicMe)
def change_me(changes: ChangeMe) -> Member:
    with Session(engine, expire_on_commit=False) as session:
        me = session.get_one(Member, 1)
        me.name = changes.name
        session.commit()
        return me


@app.put("/books/{isbn}")
def add_by_number(isbn: Annotated[str, Path(pattern=r"^[0-9]{3,13}$")]) -> BookFacts:
    try:
        facts = BookFacts.model_validate_json(ask_service(isbn).content)
    except (httpx2.HTTPError, ValidationError) as error:
        raise HTTPException(502, "The book service gave no useful answer") from error
    with Session(engine) as session:
        session.merge(Book(isbn=isbn, title=facts.title, pages=facts.pages))
        session.commit()
    return facts


if __name__ == "__main__":
    client = TestClient(app)
    print("the answer:", client.get("/me").json())
    attempt = client.patch("/me", json={"name": "Asha", "is_librarian": True})
    print("librarian?", attempt.status_code)
    print("the old route:", client.get("/v0/members").status_code)
    print("a good book:", client.put("/books/978").json())
    print("an evil book:", client.put("/books/666").json())
