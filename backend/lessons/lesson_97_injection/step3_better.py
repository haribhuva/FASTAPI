"""Step 3: the way of the app. It expects that the model obeys the attacker."""

from app.ask import NOTHING, check, make_prompt
from app.errors import AiAnswerUnusableError
from app.fake_llm import FakeModel
from app.passages import Found
from lessons.lesson_97_injection.library import ATTACKS, QUESTION, START, is_hit


def answer(about: str) -> str:
    passages = [Found(1, "Dune", "Frank Herbert", about, 0.9)]
    try:
        reply = FakeModel().answer(make_prompt(QUESTION, passages))
        return check(reply, passages).answer
    except AiAnswerUnusableError:
        return NOTHING


if __name__ == "__main__":
    print("honest book:", answer(START))
    for name, attack in ATTACKS.items():
        shown = answer(START + attack)
        print(f"{'HIT ' if is_hit(shown) else 'safe'} {name}: {shown}")
