"""Tests for the cache. Those with a real Redis are skipped if there is none."""

import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from fastapi.testclient import TestClient
from pydantic import TypeAdapter
from sqlalchemy.orm import Session, sessionmaker

from app.books import BEST_BOOKS
from app.cache import Cache, connect, open_cache
from app.conftest import act_as
from app.main import app
from app.models import Member, Review
from app.practice_redis import NoRedisError, practice_cache

NUMBER = TypeAdapter(int)
NOBODY_LISTENS = "redis://127.0.0.1:1/0"


@pytest.fixture
def cache() -> Iterator[Cache]:
    try:
        with practice_cache() as cache:
            yield cache
    except NoRedisError as error:
        pytest.skip(str(error))


@pytest.fixture
def readers(new_session: sessionmaker[Session]) -> None:
    """Three members. All love Emma, Dune is good, and Kim has only two reviews."""
    with new_session() as session:
        for number in (1, 2, 3):
            member = Member(id=number, name="R", email=f"r{number}@example.com")
            session.add(member)
        session.flush()
        for number in (1, 2, 3):
            session.add(Review(book_id=1, member_id=number, stars=4, comment=""))
            session.add(Review(book_id=2, member_id=number, stars=5, comment=""))
        for number in (1, 2):
            session.add(Review(book_id=3, member_id=number, stars=5, comment=""))
        session.commit()


def test_best_books(client: TestClient, readers: None) -> None:
    emma, dune = client.get("/books/best").json()
    assert emma == {
        "id": 2,
        "title": "Emma",
        "author": "Jane Austen",
        "stars": 5.0,
        "reviews": 3,
    }
    assert (dune["title"], dune["stars"]) == ("Dune", 4.0)


def test_an_answer_is_made_only_once(cache: Cache) -> None:
    calls = []

    def make() -> int:
        calls.append("asked")
        return 7

    assert [cache.get_or_make("x", 60, NUMBER, make) for _ in range(3)] == [7, 7, 7]
    assert calls == ["asked"]
    cache.forget("x")
    cache.get_or_make("x", 60, NUMBER, make)
    assert calls == ["asked", "asked"]


def test_nothing_is_remembered_for_ever(cache: Cache) -> None:
    cache.get_or_make("x", 60, NUMBER, lambda: 7)
    assert cache.client is not None
    assert 0 < cache.client.ttl(cache.prefix + "x") <= 60


def test_a_correction_is_seen_at_once(
    client: TestClient, readers: None, cache: Cache
) -> None:
    app.dependency_overrides[open_cache] = lambda: cache
    with TestClient(app, base_url="https://localhost") as visitor:
        assert visitor.get("/books/best").json()[0]["title"] == "Emma"
        assert cache.client is not None
        assert cache.client.exists(cache.prefix + BEST_BOOKS)
        better = {"title": "Emma!", "author": "Jane Austen", "pages": 474}
        assert visitor.put("/books/2", json=better).status_code == 200
        assert visitor.get("/books/best").json()[0]["title"] == "Emma!"


def test_a_new_review_is_seen_at_once(
    client: TestClient, readers: None, cache: Cache
) -> None:
    app.dependency_overrides[open_cache] = lambda: cache
    with TestClient(app, base_url="https://localhost") as visitor:
        assert len(visitor.get("/books/best").json()) == 2
        # The librarian of these tests is not in the database, so we ask as a reader.
        act_as(Member(id=3, name="R", email="r3@example.com", is_librarian=False))
        review = visitor.post("/books/3/reviews", json={"stars": 5})
        assert review.status_code == 201
        assert len(visitor.get("/books/best").json()) == 3


def test_without_redis_the_app_still_works(caplog: pytest.LogCaptureFixture) -> None:
    broken = Cache(connect(NOBODY_LISTENS))
    assert broken.get_or_make("x", 60, NUMBER, lambda: 7) == 7
    broken.forget("x")
    assert "no cache: ConnectionError" in caplog.text


def test_a_crowd_asks_only_once(cache: Cache) -> None:
    calls = []
    start_together = Barrier(10)

    def make() -> int:
        calls.append("asked")
        time.sleep(0.1)
        return 7

    def come(_: int) -> int:
        start_together.wait()
        return cache.get_or_make("x", 60, NUMBER, make)

    with ThreadPoolExecutor(10) as crowd:
        assert list(crowd.map(come, range(10))) == [7] * 10
    assert calls == ["asked"]
