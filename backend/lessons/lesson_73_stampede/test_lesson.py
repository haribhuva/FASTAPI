"""These tests check the claims of lesson 73."""

from fastapi.testclient import TestClient

from lessons.lesson_73_stampede import step1_works, step3_better
from lessons.lesson_73_stampede.library import Database, Memory, crowd


def test_one_after_another_asks_once() -> None:
    memory, database = Memory(), Database()
    for _ in range(5):
        step1_works.best_books(memory, database)
    assert database.asked == 1


def test_a_crowd_asks_many_times() -> None:
    memory, database = Memory(), Database()
    crowd(lambda: step1_works.best_books(memory, database), visitors=20)
    assert database.asked > 10


def test_with_a_lock_only_one_asks() -> None:
    memory, database = Memory(), Database()
    crowd(lambda: step3_better.best_books(memory, database), visitors=20)
    assert database.asked == 1


def test_a_known_page_is_not_sent_again() -> None:
    client = TestClient(step3_better.app)
    first = client.get("/best")
    assert first.headers["cache-control"] == "public, max-age=60"
    again = client.get("/best", headers={"If-None-Match": first.headers["etag"]})
    assert (again.status_code, again.content) == (304, b"")
    other = client.get("/best", headers={"If-None-Match": '"old"'})
    assert other.status_code == 200
