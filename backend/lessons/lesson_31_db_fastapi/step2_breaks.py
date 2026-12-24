"""Step 2: DO NOT USE IN PRODUCTION. A promise too early, and a desk for everybody."""

import logging
import tempfile
from collections import Counter
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from lessons.lesson_31_db_fastapi.models import Base, Book, NewBook


def make_app(file: Path) -> FastAPI:
    app = FastAPI()
    engine = create_engine(f"sqlite:///{file}")
    Base.metadata.create_all(engine)
    new_session = sessionmaker(engine, expire_on_commit=False)
    everybody = new_session()  # The mistake: one session for all requests.

    def commit_at_the_end() -> Iterator[Session]:
        with new_session() as session:
            yield session
            session.commit()  # The mistake: the answer has already left.

    @app.post("/late", status_code=201)
    def add_late(
        new_book: NewBook, db: Annotated[Session, Depends(commit_at_the_end)]
    ) -> dict[str, str]:
        db.add(Book(**new_book.model_dump()))
        return {"message": f"{new_book.title} is on the shelf"}

    @app.post("/shared", status_code=201)
    def add_shared(new_book: NewBook) -> dict[str, str]:
        everybody.add(Book(**new_book.model_dump()))
        everybody.commit()
        return {"message": f"{new_book.title} is on the shelf"}

    @app.get("/titles")
    def titles() -> list[str]:
        with new_session() as session:
            return list(session.scalars(select(Book.title).order_by(Book.id)))

    return app


def add_twice(client: TestClient) -> list[int]:
    answers = [client.post("/late", json={"title": "Emma"}) for _ in range(2)]
    return [answer.status_code for answer in answers]


def add_many_at_once(client: TestClient, number: int) -> Counter[int]:
    def add(n: int) -> int:
        return client.post("/shared", json={"title": f"Book {n}"}).status_code

    with ThreadPoolExecutor(max_workers=8) as pool:
        return Counter(pool.map(add, range(number)))


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    with tempfile.TemporaryDirectory() as folder:
        app = make_app(Path(folder) / "library.db")
        with TestClient(app, raise_server_exceptions=False) as client:
            print("1. a commit after the answer, for the same title twice")
            print("   answers:", add_twice(client))
            print("   on the shelf:", client.get("/titles").json())

            print("2. one session for 200 visitors, 8 at a time")
            print("   answers:", dict(add_many_at_once(client, 200)))
            print("   on the shelf:", len(client.get("/titles").json()) - 1)
