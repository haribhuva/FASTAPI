"""Step 1: the same question costs only once."""

from app.fake_llm import FakeModel
from app.llm import Prompt


class Memory:
    """In the app, this is Redis (lesson 72). Here, a dictionary is enough."""

    def __init__(self, model: FakeModel) -> None:
        self.model = model
        self.answers: dict[str, str] = {}

    def ask(self, question: str) -> str:
        key = " ".join(question.casefold().split())
        if key not in self.answers:
            prompt = Prompt("Be kind.", [{"role": "user", "content": question}])
            self.answers[key] = self.model.answer(prompt).text
        return self.answers[key]


if __name__ == "__main__":
    model = FakeModel()
    memory = Memory(model)
    for question in ("Who wrote Dune?", "who wrote  DUNE?", "Who wrote Emma?"):
        print(memory.ask(question))
    print("the model was asked", len(model.prompts), "times")
