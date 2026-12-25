"""Step 1: the answer goes into a page, and everything looks good."""

from app.fake_llm import FakeModel
from app.llm import Prompt


def make_page(answer: str) -> str:
    """This is what innerHTML does in the browser: text becomes a part of the page."""
    return f"<p>{answer}</p>"


def show(model: FakeModel, question: str) -> str:
    prompt = Prompt("Be kind.", [{"role": "user", "content": question}])
    return make_page(model.answer(prompt).text)


if __name__ == "__main__":
    print(show(FakeModel(["We have <b>Dune</b>."]), "Do you have Dune?"))
