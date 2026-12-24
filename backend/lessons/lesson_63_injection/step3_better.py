"""Step 3: values travel separately, and names come from our own list."""

from typing import Literal

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from lessons.lesson_63_injection.library import Book, filled

app = FastAPI()
engine = filled()

SORTS = {"title": Book.title, "pages": Book.pages}


@app.get("/books")
def search(word: str = "", sort: Literal["title", "pages"] = "title") -> list[str]:
    question = (
        select(Book.title)
        .where(Book.title.icontains(word, autoescape=True))
        .order_by(SORTS[sort])
    )
    with Session(engine) as session:
        return list(session.scalars(question))


if __name__ == "__main__":
    from lessons.lesson_63_injection.step2_breaks import (
        steal_by_sorting,
        steal_directly,
    )

    client = TestClient(app)
    print(client.get("/books", params={"word": "u"}).json())
    print("directly:  ", steal_directly(client))
    print("by sorting:", steal_by_sorting(client) or "(nothing)")
    print(select(Book.title).where(Book.title == "Dune' OR 1=1 --"))
