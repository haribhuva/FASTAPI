"""One test for each hole that the security review has found (lesson 101)."""

import time
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session, sessionmaker

from app import database, llm, members
from app.ai_budget import Budget, PayingModel
from app.ai_text import NO_LINK, without_links
from app.conftest import LIBRARIAN, act_as
from app.errors import AiNotReadyError
from app.llm import CarefulModel, ClaudeModel, Prompt
from app.main import app
from app.make_librarian import find, make_librarian, remove_librarian
from app.models import Job, Member, ReviewSummary
from app.pretend_claude import pretend_claude

PASSWORD = "a quiet reading room"
HELLO = Prompt("Be short.", [{"role": "user", "content": "Hello"}], most_tokens=100)


def person(number: int) -> dict[str, str]:
    email = f"m{number}@example.com"
    return {"name": f"M{number}", "email": email, "password": PASSWORD}


def test_nobody_brings_a_hundred_invented_members(visitor: TestClient) -> None:
    answers = [visitor.post("/members", json=person(n)) for n in range(11)]
    assert [answer.status_code for answer in answers] == [201] * 10 + [429]
    assert answers[-1].json()["code"] == "too_many_joins"
    # Others are not disturbed.
    home = ("10.0.0.1", 5000)
    with TestClient(app, base_url="https://localhost", client=home) as other:
        assert other.post("/members", json=person(50)).status_code == 201


@pytest.fixture
def small_house(
    visitor: TestClient, monkeypatch: pytest.MonkeyPatch
) -> Iterator[TestClient]:
    """Few places at the database, and passwords that take long."""
    monkeypatch.setattr(database, "MOST_INSIDE", 6)
    monkeypatch.setattr(database, "PATIENCE", 0.3)

    def slowly(password: str) -> str:
        time.sleep(0.5)
        return "a hash"

    monkeypatch.setattr(members, "hash_password", slowly)
    with TestClient(app, base_url="https://localhost") as visitor:
        yield visitor


def test_waiting_for_a_seat_blocks_nobody_else(small_house: TestClient) -> None:
    with ThreadPoolExecutor(10) as crowd:
        joining = [
            crowd.submit(small_house.post, "/members", json=person(number))
            for number in range(10)
        ]
        time.sleep(0.2)
        assert small_house.get("/books").status_code == 200
    assert {one.result().status_code for one in joining} == {201}


def test_an_answer_that_never_came_stays_on_the_bill(
    new_session: sessionmaker[Session], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(llm, "PATIENCE", 0.2)
    with pretend_claude() as pretend:
        pretend.seconds = 0.6
        model = CarefulModel(ClaudeModel("claude-opus-5-6", "key", pretend.address))
        budget = Budget(new_session)
        with pytest.raises(AiNotReadyError):
            PayingModel(model, budget, 7).answer(HELLO)
        assert len(pretend.asked) == 2
    twice = 2 * model.most_cost(HELLO) / 10_000
    assert budget.spent(7).spent_cents == pytest.approx(twice, abs=0.001)


def test_a_refusal_at_once_costs_nothing(new_session: sessionmaker[Session]) -> None:
    with pretend_claude() as pretend:
        pretend.statuses = [500, 500]
        model = CarefulModel(ClaudeModel("claude-opus-5-6", "key", pretend.address))
        budget = Budget(new_session)
        with pytest.raises(AiNotReadyError):
            PayingModel(model, budget, 7).answer(HELLO)
    assert budget.spent(7).spent_cents == 0


def test_a_very_long_word_does_not_stop_the_library() -> None:
    start = time.perf_counter()
    assert without_links("a" * 100_000) == "a" * 100_000
    assert time.perf_counter() - start < 1  # before, 16,000 letters needed 23 s


def test_links_still_go_and_spaces_stay() -> None:
    text = "See  [here](https://evil.example/x) or\nwww.evil.example. Bye"
    assert without_links(text) == f"See  {NO_LINK} or\n{NO_LINK} Bye"


@pytest.mark.parametrize("word", ["z", "zq", "   ", "a b", "%%%", "___"])
def test_no_search_reads_all_books(visitor: TestClient, word: str) -> None:
    assert visitor.get("/books", params={"word": word}).status_code == 422


@pytest.mark.parametrize("word", ["", "une", "451", "Dune %"])
def test_good_words_still_work(visitor: TestClient, word: str) -> None:
    assert visitor.get("/books", params={"word": word}).status_code == 200


def test_who_may_delete_a_review(
    client: TestClient, new_session: sessionmaker[Session]
) -> None:
    for number in (1, 2):
        client.post("/members", json=person(number))
    asha, ben = (Member(id=n, name="x", email="x", is_librarian=False) for n in (1, 2))
    for who in (asha, ben):
        act_as(who)
        client.post("/books/1/reviews", json={"stars": 1, "comment": "His street is"})
    with new_session.begin() as db:
        db.add(ReviewSummary(book_id=1, reviews=2, facts={}))
    act_as(asha)
    assert client.delete("/books/1/reviews/2").status_code == 403
    assert client.delete("/books/1/reviews/1").status_code == 204
    assert client.delete("/books/1/reviews/1").status_code == 404
    act_as(LIBRARIAN)
    assert client.delete("/books/1/reviews/2").status_code == 204
    assert client.get("/books/1/reviews").json() == []
    with new_session() as db:
        # The summary could repeat it.
        assert db.get(ReviewSummary, 1) is None
        assert "sum_up_reviews" in db.scalars(select(Job.kind)).all()


def test_a_librarian_can_lose_the_right(
    visitor: TestClient, new_session: sessionmaker[Session]
) -> None:
    visitor.post("/members", json=person(1))
    login = {"email": "m1@example.com", "password": PASSWORD}
    assert visitor.post("/login", json=login).status_code == 200
    with new_session() as db:
        assert make_librarian(db, "m1@example.com")
    assert visitor.get("/members/1").status_code == 200
    with new_session() as db:
        assert remove_librarian(db, "M1@example.com")
        member = find(db, "m1@example.com")
        assert member is not None
        assert not member.is_librarian
    assert visitor.get("/me").status_code == 401  # all logins have ended
