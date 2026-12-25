"""A tiny library with two members, and helpers to play a model."""

from dataclasses import dataclass, field

from app.llm import Reply, ToolCall


@dataclass
class TinyLibrary:
    loans: dict[int, list[str]] = field(
        default_factory=lambda: {1: ["Dune"], 2: ["How to Leave Your Husband"]}
    )
    books: list[str] = field(default_factory=lambda: ["Dune", "Emma", "Kim"])

    def show_loans(self, member_id: int) -> list[str]:
        return self.loans[member_id]

    def delete_books(self) -> str:
        """For the yearly cleaning. Nobody thought of a model here."""
        self.books.clear()
        return "all gone"


def wants(name: str, **inputs: object) -> Reply:
    """What a model says when it wants to use a tool."""
    call = ToolCall("call_1", name, inputs)
    block = {"type": "tool_use", "id": call.id, "name": name, "input": inputs}
    return Reply("", 50, 20, "wants_tools", (call,), [block])
