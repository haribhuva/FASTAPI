"""Step 3: put the highest price aside first. Give back afterwards."""

from collections.abc import Iterator
from contextlib import contextmanager
from unittest.mock import patch

from app import ai_budget
from app.ai_budget import MILLIONTHS_IN_A_CENT, Budget, PayingModel
from app.errors import BudgetSpentError
from app.llm import CarefulModel
from lessons.lesson_96_budgets.library import QUESTION, Factory, practice_library
from lessons.lesson_96_budgets.step2_breaks import all_at_once, long_talker

ASHA = 1


@contextmanager
def ten_cents() -> Iterator[None]:
    """The limit of the app comes from the settings. Here, everybody has 10 cents."""
    with patch.object(ai_budget, "limit_of", lambda _: 10 * MILLIONTHS_IN_A_CENT):
        yield


def try_forty(new_session: Factory, model: CarefulModel) -> tuple[int, float]:
    budget = Budget(new_session)
    paying = PayingModel(model, budget, ASHA)

    def ask() -> bool:
        try:
            paying.answer(QUESTION)
        except BudgetSpentError:
            return False
        return True

    return all_at_once(ask), budget.spent(ASHA).spent_cents


if __name__ == "__main__":
    with practice_library() as new_session, ten_cents():
        answered, spent = try_forty(new_session, long_talker())
    print(f"allowed: 10 cents. {answered} of 40 answered, spent {spent:.1f} cents")
