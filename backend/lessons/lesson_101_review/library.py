"""The real app with an empty practice database, and a list of findings."""

import logging
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session, sessionmaker

from app.cache import Cache, open_cache
from app.database import Base, make_engine, open_database
from app.limits import Buckets
from app.main import app, buckets
from app.members import joins
from app.models import Book

PASSWORD = "a quiet reading room"
BOOKS, COPIES = 20, 3


@contextmanager
def practice_app(join_limit: Buckets | None = None) -> Iterator[TestClient]:
    """60 books, no members. The limit for new members can be another one."""
    before, visits_before = joins.wait_for, buckets.wait_for
    log = logging.getLogger("library")
    level = log.level
    log.setLevel(logging.CRITICAL)  # only for the lesson, so that you see the result
    with TemporaryDirectory() as folder:
        engine = make_engine(f"sqlite:///{folder}/library.db")
        Base.metadata.create_all(engine)
        factory: sessionmaker[Session] = sessionmaker(engine, expire_on_commit=False)
        with factory() as session:
            for number in range(1, BOOKS + 1):
                facts = {"title": f"Book {number}", "author": "Somebody"}
                session.add(Book(**facts, pages=100, copies=COPIES))
            session.commit()
        app.dependency_overrides[open_database] = lambda: factory
        app.dependency_overrides[open_cache] = lambda: Cache(None)
        for one in (joins, buckets):
            one.shared = Cache(None)
            one.forget()
        # The general limit (lesson 52) only slows a real attacker down, who needs
        # more time. Here, a quick computer would run into it, and a slow one not.
        buckets.wait_for = Buckets(1_000_000, 1).wait_for
        if join_limit:
            joins.wait_for = join_limit.wait_for
        try:
            with TestClient(app, base_url="https://localhost") as visitor:
                yield visitor
        finally:
            joins.wait_for, buckets.wait_for = before, visits_before
            log.setLevel(level)
            app.dependency_overrides.clear()
            engine.dispose()


def all_books(visitor: TestClient) -> list[dict[str, int]]:
    return visitor.get("/books?limit=100").json()


def empty_the_shelves(visitor: TestClient, helpers: int) -> tuple[int, int]:
    """One person invents members, and each one borrows all that is there.

    Return how many members were accepted, and how many copies are left.
    """
    accepted = 0
    for number in range(helpers):
        email = f"invented-{number}@example.com"
        person = {"name": "Nobody", "email": email, "password": PASSWORD}
        joined = visitor.post("/members", json=person)
        if joined.status_code != 201:
            continue
        accepted += 1
        visitor.post("/login", json={"email": email, "password": PASSWORD})
        for book in all_books(visitor):
            if book["copies"] == 0:
                continue
            loan = {"book_id": book["id"], "member_id": joined.json()["id"]}
            if visitor.post("/loans", json=loan).status_code != 201:
                break  # five books each, and no more (lesson 64)
    return accepted, sum(book["copies"] for book in all_books(visitor))


@dataclass(frozen=True)
class Finding:
    name: str
    likely: int  # 1: hardly anybody does this. 3: it will happen
    harm: int  # 1: annoying. 3: the library or its people suffer
    repaired: bool

    @property
    def risk(self) -> int:
        return self.likely * self.harm


# What the review of our own app has found, in the order in which we found it.
FINDINGS = [
    Finding("a search with two letters reads all books", 2, 2, True),
    Finding("too many visitors at once: the app stands still", 3, 3, True),
    Finding("one person invents many members, and borrows everything", 3, 3, False),
    Finding("55 people who join block all others", 3, 2, True),
    Finding("an AI answer that comes too late is booked as free", 2, 3, True),
    Finding("a very long word in an AI answer stops the app", 2, 2, True),
    Finding("nobody can delete a review, or take a right away", 3, 2, True),
    Finding("no way to delete an account, or to get a new password", 3, 2, False),
    Finding("joining tells who is a member already", 3, 1, False),
    Finding("a stranger joins with the address of a future librarian", 1, 3, True),
    Finding("all visitors with IPv6 look like one", 2, 2, True),
    Finding("the logs fill the disk", 1, 2, True),
    Finding("the app is the administrator of the database", 1, 3, False),
]
