# Lesson 89: Solutions

## Easy

1. "Did it finish?" It was cut off. (The shape would find it too.)
2. The shape: `ge=0`.
3. The facts. No schema can see this.
4. "Did it finish?" with `refused`, or the shape.
5. The facts. We compare it with the text.

## Medium

`my_card.py`:

```python
from typing import Annotated, Literal

from pydantic import BaseModel, Field


class HonestCard(BaseModel):
    kind: Literal["novel", "children", "facts", "poems"]
    from_age: Annotated[int, Field(ge=0, le=18)] | None
    sure: bool


def for_shelf(card: HonestCard) -> str:
    if card.from_age is None or not card.sure:
        return "ask a person"
    return "children" if card.from_age <= 12 else "adults"
```

`sure` is helpful, but it is no proof. The model can be sure and wrong.

## Hard

`my_repair.py`:

```python
from dataclasses import replace

from pydantic import BaseModel, ValidationError

from app.llm import Model, Prompt, read_shape


def ask_and_repair[T: BaseModel](prompt: Prompt, shape: type[T], model: Model) -> T:
    reply = model.answer(prompt)
    try:
        return shape.model_validate_json(reply.text)
    except ValidationError as error:
        wrong = ", ".join(
            f"{'.'.join(map(str, one['loc'])) or 'everything'} ({one['type']})"
            for one in error.errors()
        )
    messages = [
        *prompt.messages,
        {"role": "assistant", "content": reply.text or "(empty)"},
        {"role": "user", "content": f"These fields were wrong: {wrong}. Again."},
    ]
    return read_shape(model.answer(replace(prompt, messages=messages)), shape)
```

`test_my_answers.py`:

```python
import pytest

from app.errors import AiAnswerUnusableError
from app.fake_llm import FakeModel
from lessons.lesson_89_structured.library import GOOD
from lessons.lesson_89_structured.my_card import HonestCard, for_shelf
from lessons.lesson_89_structured.my_repair import ask_and_repair
from lessons.lesson_89_structured.step1_works import BookCard, make_prompt


@pytest.mark.parametrize(
    ("age", "sure", "shelf"),
    [
        (12, True, "children"),
        (13, True, "adults"),
        (None, True, "ask a person"),
        (12, False, "ask a person"),
    ],
)
def test_the_shelf(age: int | None, sure: bool, shelf: str) -> None:
    assert for_shelf(HonestCard(kind="novel", from_age=age, sure=sure)) == shelf


def test_the_model_hears_what_was_wrong() -> None:
    bad = '{"kind": "novel", "from_age": 120, "keywords": []}'
    model = FakeModel([bad, GOOD])
    card = ask_and_repair(make_prompt("A desert"), BookCard, model)
    assert card.from_age == 12
    second = str(model.prompts[1].messages)
    assert "from_age (less_than_equal)" in second
    with pytest.raises(AiAnswerUnusableError):
        ask_and_repair(make_prompt("A desert"), BookCard, FakeModel([bad, bad]))
```

The second prompt is longer, so it costs more. For small mistakes, it is worth it. If the answer was refused, it does not help.

## Quiz

1. It may be cut off or refused. And not every rule of ours is known to the provider.
2. Nobody sees them. They land in the database.
3. A bad answer costs just as much. If the check came first, an error would jump over the bill.
4. Whole numbers are exact. Numbers with a comma are rounded.
5. The one that you do not ask.
