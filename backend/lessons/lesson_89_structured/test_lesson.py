"""These tests check the claims of lesson 89. More are in app/test_llm.py."""

import pytest

from app.errors import AiAnswerUnusableError
from app.fake_llm import FakeModel
from app.llm import CarefulModel
from lessons.lesson_89_structured.library import ANSWERS, GOOD
from lessons.lesson_89_structured.step2_breaks import count
from lessons.lesson_89_structured.step3_better import Bill, suggest_card

ABOUT = "a desert planet with spice"


def test_hope_accepts_wrong_answers() -> None:
    assert count() == (1, 4, 5)


@pytest.mark.parametrize("bad", ANSWERS[1:])
def test_every_bad_answer_is_noticed_and_paid(bad: str) -> None:
    bill = Bill()
    card = suggest_card(ABOUT, CarefulModel(FakeModel([bad, GOOD])), bill)
    assert (card.from_age, bill.questions) == (12, 2)
    with pytest.raises(AiAnswerUnusableError):
        suggest_card(ABOUT, CarefulModel(FakeModel([bad, bad])), bill)
    assert bill.questions == 4


def test_an_invented_keyword_is_removed() -> None:
    model = CarefulModel(FakeModel([GOOD]))
    assert suggest_card("only a desert", model, Bill()).keywords == ["desert"]
