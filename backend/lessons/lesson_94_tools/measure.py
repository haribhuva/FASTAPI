"""Every round sends everything again. What does that cost?"""

from app.ai_budget import MILLIONTHS_IN_A_CENT
from app.assistant import RULES, TOOLS
from app.fake_llm import FakeModel
from app.llm import CarefulModel, Prompt
from lessons.lesson_94_tools.library import wants


def cost_of(rounds: int) -> tuple[int, float]:
    """Tokens sent, and cents, if the model uses a tool in every round."""
    model = CarefulModel(FakeModel())
    messages: list[dict] = [{"role": "user", "content": "Find me a good book"}]
    result = {"type": "tool_result", "tool_use_id": "call_1", "content": "text " * 200}
    sent = bill = 0
    for _ in range(rounds):
        prompt = Prompt(RULES, [*messages], tools=TOOLS)
        tokens = prompt.size() * 3 // 4
        sent += tokens
        bill += model.cost(tokens, 60)
        messages.append({"role": "assistant", "content": wants("find_books").raw})
        messages.append({"role": "user", "content": [result]})
    return sent, bill / MILLIONTHS_IN_A_CENT


if __name__ == "__main__":
    for rounds in (1, 2, 4, 20):
        sent, cents = cost_of(rounds)
        print(f"{rounds:2} rounds: {sent:6,} tokens sent, {cents:5.2f} cents")
