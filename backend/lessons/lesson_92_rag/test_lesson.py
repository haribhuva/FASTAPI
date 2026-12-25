"""These tests check the claims of lesson 92. More are in app/test_ask.py."""

from collections.abc import Iterator

import pytest
from sqlalchemy.orm import Session

from app.ask import NOTHING
from app.fake_llm import FakeModel
from app.meaning import FakeEmbedder
from lessons.lesson_92_rag.library import practice_library
from lessons.lesson_92_rag.measure import try_length
from lessons.lesson_92_rag.step1_works import QUESTION, answer
from lessons.lesson_92_rag.step2_breaks import WantsToPlease, believe
from lessons.lesson_92_rag.step3_better import ask

CAR = "How do I repair the brakes of my car?"


@pytest.fixture
def db() -> Iterator[Session]:
    with practice_library() as session:
        yield session


def test_the_answer_comes_from_the_passage(db: Session) -> None:
    assert "Baloo" in answer(db, QUESTION)


def test_without_a_check_an_invented_book_gets_through(db: Session) -> None:
    assert "The Complete Car Book" in believe(db, CAR)


def test_the_app_refuses_inventions(db: Session) -> None:
    good = ask(db, QUESTION, WantsToPlease())
    assert [source.title for source in good.sources] == ["The Jungle Book"]
    assert ask(db, CAR, WantsToPlease()).answer == NOTHING
    for lie in ("The tiger [9].", "The tiger."):
        assert ask(db, QUESTION, FakeModel([lie])).answer == NOTHING


def test_long_passages_send_more(db: Session) -> None:
    _, few = try_length(150, FakeEmbedder())
    share, many = try_length(3_000, FakeEmbedder())
    assert share == 1  # everything is in one passage, so it is always found
    assert many > 5 * few
