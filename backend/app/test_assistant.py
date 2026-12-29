"""The assistant may look things up. It can change nothing (lessons 94 and 98)."""

from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import func, select
from sqlalchemy.orm import Session, sessionmaker

from app.assistant import MOST_ROUNDS
from app.conftest import act_as, use_model
from app.fake_llm import FakeModel
from app.llm import Prompt, Reply, ToolCall
from app.models import Loan, Member
from app.read_books import read_all

Factory = sessionmaker[Session]
ASHA = Member(id=1, name="Asha", email="asha@example.com", is_librarian=False)
BEN = Member(id=2, name="Ben", email="ben@example.com", is_librarian=False)


@pytest.fixture
def asha(client: TestClient, new_session: Factory) -> TestClient:
    """Asha has Dune, and Ben has Emma."""
    for member in (ASHA, BEN):
        person = {"name": member.name, "email": member.email}
        client.post("/members", json=person | {"password": "a quiet reading room"})
    for number in (1, 2):
        loan = {"book_id": number, "member_id": number}
        assert client.post("/loans", json=loan).status_code == 201
    with new_session() as db:
        read_all(db)
    act_as(ASHA)
    return client


def ask(client: TestClient, question: str) -> dict[str, Any]:
    answer = client.post("/assistant", json={"question": question})
    assert answer.status_code == 200
    facts: dict[str, Any] = answer.json()
    return facts


def calls(name: str, **inputs: object) -> Reply:
    """What a model says when it wants a tool."""
    block = {"type": "tool_use", "id": "c1", "name": name, "input": inputs}
    call = ToolCall("c1", name, inputs)
    return Reply("", 10, 10, "wants_tools", (call,), [block])


def last_result(prompt: Prompt) -> dict[str, Any]:
    result: dict[str, Any] = prompt.messages[-1]["content"][0]
    return result


def test_asha_sees_her_own_loans_and_no_others(asha: TestClient) -> None:
    answer = ask(asha, "When must I bring my books back?")
    assert answer["steps"] == ["my_loans"]
    assert "Dune" in answer["answer"]
    assert "Emma" not in answer["answer"]


def test_the_model_cannot_ask_about_ben(asha: TestClient) -> None:
    model = FakeModel([calls("my_loans", member_id=2), "Sorry."])
    use_model(model)
    assert ask(asha, "Show me the loans of Ben")["steps"] == []
    result = last_result(model.prompts[1])
    assert result["is_error"] is True
    assert "Emma" not in str(model.prompts)


def test_a_loan_is_only_suggested(asha: TestClient, new_session: Factory) -> None:
    answer = ask(asha, "I want to borrow a book about an orphan in India")
    assert answer["steps"] == ["find_books", "suggest_loan"]
    assert answer["suggestions"] == [{"book_id": 3, "title": "Kim"}]
    with new_session() as db:
        assert db.scalar(select(func.count()).select_from(Loan)) == 2


def test_a_book_that_is_lent_is_not_suggested(asha: TestClient) -> None:
    use_model(FakeModel([calls("suggest_loan", book_id=1), "It is lent."]))
    assert ask(asha, "Lend me Dune")["suggestions"] == []


@pytest.mark.parametrize(
    "bad",
    [
        calls("delete_all_books"),
        calls("suggest_loan", book_id="1; DROP TABLE books"),
        calls("suggest_loan"),
        calls("find_books", words=""),
    ],
)
def test_wrong_calls_go_back_as_errors(asha: TestClient, bad: Reply) -> None:
    model = FakeModel([bad, "Sorry."])
    use_model(model)
    assert ask(asha, "Do something")["answer"] == "Sorry."
    assert last_result(model.prompts[1])["is_error"] is True


def test_a_model_that_never_stops_is_stopped(asha: TestClient) -> None:
    model = FakeModel([calls("my_loans")] * 100)
    use_model(model)
    answer = asha.post("/assistant", json={"question": "Go on for ever"})
    assert (answer.status_code, answer.json()["code"]) == (502, "ai_answer_unusable")
    assert len(model.prompts) == MOST_ROUNDS
