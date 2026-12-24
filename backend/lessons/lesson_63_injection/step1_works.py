"""Step 1: search and sort books, with SQL that we put together ourselves."""

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from lessons.lesson_63_injection.library import filled

app = FastAPI()
engine = filled()


@app.get("/books")
def search(word: str = "", sort: str = "title") -> list[str]:
    question = f"SELECT title FROM books WHERE title LIKE '%{word}%' ORDER BY {sort}"
    with Session(engine) as session:
        return [str(title) for title in session.scalars(text(question))]


if __name__ == "__main__":
    client = TestClient(app)
    print(client.get("/books", params={"word": "u"}).json())
    print(client.get("/books", params={"sort": "pages"}).json())
