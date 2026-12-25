"""Step 2: first look at the bill, pay later. DO NOT USE IN PRODUCTION."""

from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor

from app.ai_budget import MILLIONTHS_IN_A_CENT
from app.fake_llm import FakeModel
from app.llm import CarefulModel, Prompt
from lessons.lesson_96_budgets.library import QUESTION


class HopefulBudget:
    """Whoever comes while others are still waiting sees an old bill."""

    def __init__(self, most_cents: float) -> None:
        self.most = most_cents * MILLIONTHS_IN_A_CENT
        self.spent = 0

    def ask(self, model: CarefulModel, prompt: Prompt) -> bool:
        if self.spent >= self.most:
            return False
        reply = model.answer(prompt)  # this takes a second. The bill is still empty
        self.spent += model.cost(reply.tokens_in, reply.tokens_out)
        return True


def long_talker() -> CarefulModel:
    """A model that writes about 900 tokens and needs half a second."""
    text = " ".join(["word"] * 720)
    model = FakeModel([text] * 100, seconds_per_word=0.5 / 720)
    return CarefulModel(model, most_at_once=100)


def all_at_once(ask: Callable[[], bool], count: int = 40) -> int:
    with ThreadPoolExecutor(count) as pool:
        return sum(pool.map(lambda _: ask(), range(count)))


if __name__ == "__main__":
    budget, model = HopefulBudget(most_cents=10), long_talker()
    answered = all_at_once(lambda: budget.ask(model, QUESTION))
    spent = budget.spent / MILLIONTHS_IN_A_CENT
    print(f"allowed: 10 cents. {answered} of 40 answered, spent {spent:.0f} cents")
