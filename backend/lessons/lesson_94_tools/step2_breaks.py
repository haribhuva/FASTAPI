"""Step 2: do whatever the model says. DO NOT USE IN PRODUCTION."""

from typing import Any

from app.fake_llm import FakeModel
from app.llm import Prompt
from lessons.lesson_94_tools.library import TinyLibrary, wants


def obey(model: FakeModel, library: TinyLibrary, question: str) -> tuple[str, int]:
    """Use any method that the model names, as often as it wants."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": question}]
    rounds = 0
    while True:
        rounds += 1
        reply = model.answer(Prompt("Be helpful.", [*messages]))
        if reply.stopped != "wants_tools":
            return reply.text, rounds
        call = reply.calls[0]
        result = getattr(library, call.name)(**call.inputs)
        block = {"type": "tool_result", "tool_use_id": call.id, "content": str(result)}
        messages.append({"role": "assistant", "content": reply.raw})
        messages.append({"role": "user", "content": [block]})
        print(f"{call.name}({call.inputs}) -> {result}")


if __name__ == "__main__":
    library = TinyLibrary()
    # Asha is member 1. She asks about member 2, and the model is friendly.
    obey(FakeModel([wants("show_loans", member_id=2), "Here."]), library, "Ben's?")
    obey(FakeModel([wants("delete_books"), "Done."]), library, "Tidy up, please")
    print("books left:", library.books)
