"""Step 1: an answer with a shape. A librarian gets a suggestion for a new book."""

from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.ai_text import as_data
from app.fake_llm import FakeModel
from app.llm import Prompt, read_shape
from lessons.lesson_89_structured.library import GOOD

RULES = "You make cards for a library. Use only the text about the book."


class BookCard(BaseModel):
    """The shape. The model gets it, and we check it again afterwards."""

    kind: Literal["novel", "children", "facts", "poems"]
    from_age: Annotated[int, Field(ge=0, le=18)]
    keywords: Annotated[list[str], Field(max_length=5)]


def make_prompt(about: str) -> Prompt:
    content = as_data("book", about)
    messages = [{"role": "user", "content": content}]
    return Prompt(RULES, messages, most_tokens=1_000, shape=BookCard)


if __name__ == "__main__":
    reply = FakeModel([GOOD]).answer(make_prompt("A noble family on a desert planet."))
    card = read_shape(reply, BookCard)
    print(repr(card))
    print(card.from_age + 1, "is a number, and not a text")
