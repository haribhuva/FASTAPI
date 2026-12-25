"""Step 1: the model asks for a tool, we use it, and the model goes on."""

from typing import Any

from pydantic import BaseModel

from app.fake_llm import FakeModel
from app.llm import Prompt, Tool
from lessons.lesson_94_tools.library import wants


class Nothing(BaseModel):
    pass


COUNT = Tool("count_books", "How many books does the library have?", Nothing)


def talk(model: FakeModel, question: str) -> str:
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    first = model.answer(Prompt("Be kind.", messages, tools=(COUNT,)))
    print("the model wants:", first.calls[0].name, first.calls[0].inputs)
    result = {"type": "tool_result", "tool_use_id": first.calls[0].id, "content": "3"}
    messages.append({"role": "assistant", "content": first.raw})
    messages.append({"role": "user", "content": [result]})
    return model.answer(Prompt("Be kind.", messages, tools=(COUNT,))).text


if __name__ == "__main__":
    model = FakeModel([wants("count_books"), "We have 3 books."])
    print("the model says:", talk(model, "How many books do you have?"))
