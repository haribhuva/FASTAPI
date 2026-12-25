"""These tests check the claims of lesson 96. More are in app/test_ai_budget.py."""

from app.ai_budget import MILLIONTHS_IN_A_CENT
from app.fake_llm import FakeModel
from lessons.lesson_96_budgets.library import QUESTION, practice_library
from lessons.lesson_96_budgets.measure import write_reviews
from lessons.lesson_96_budgets.step1_works import Memory
from lessons.lesson_96_budgets.step2_breaks import (
    HopefulBudget,
    all_at_once,
    long_talker,
)
from lessons.lesson_96_budgets.step3_better import ten_cents, try_forty


def test_the_same_question_is_asked_once() -> None:
    model = FakeModel()
    memory = Memory(model)
    assert memory.ask("Who wrote Dune?") == memory.ask(" who wrote DUNE?")
    assert len(model.prompts) == 1


def test_looking_first_is_too_late() -> None:
    budget, model = HopefulBudget(most_cents=10), long_talker()
    assert all_at_once(lambda: budget.ask(model, QUESTION)) > 20
    assert budget.spent > 20 * MILLIONTHS_IN_A_CENT


def test_putting_money_aside_holds_the_limit() -> None:
    with practice_library() as new_session, ten_cents():
        answered, spent = try_forty(new_session, long_talker())
    assert 1 <= answered < 10
    assert spent <= 10


def test_fewer_summaries() -> None:
    with practice_library() as new_session:
        assert write_reviews(new_session, 24, each_time=True)[0] == 22
    with practice_library() as new_session:
        assert write_reviews(new_session, 24, each_time=False)[0] == 4
