# Lesson 10: Exercises

Write your answers in `my_models.py` in this folder. You do not need a server. You can make a model
directly, and Pydantic checks it:

```python
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class NewMember(BaseModel):
    name: str


if __name__ == "__main__":
    print(NewMember(name="Asha"))
```

Run it with `uv run python lessons/lesson_10_pydantic/my_models.py`. Bad data raises a `ValidationError`.

Keep your examples under `if __name__ == "__main__":`, because the tests import this file. **When you add a field
without a default value, give it to the members you already make too.** Otherwise they are refused.

## Easy: a new member

Give `NewMember` these fields and rules:

- `name`: 1 to 100 characters
- `age`: from 5 to 120
- `city`: text, with the default value `"Chennai"`

Make one good member and print it. Then make one with the age 200, and handle the `ValidationError` with
`try` and `except`. The message has several lines, and one of them says
`Input should be less than or equal to 120`.

## Medium: a review

Write a model called `NewReview`:

- `stars`: from 1 to 5
- `text`: 10 to 2,000 characters. Spaces at both ends do not count
- unknown fields are refused

Make one good review, and one with an unknown field.

Then answer: why does `text` need a **highest** limit?

## Hard: a rule of your own

Add a field called `phone` to `NewMember`. A visitor may write `98765 43210` or `98765-43210`. Save only the
digits, and refuse anything that does not have exactly 10 of them.

Write tests in `test_my_models.py` for a good number, a short one, and one with letters. Start with:

```python
import pytest
from pydantic import ValidationError

from lessons.lesson_10_pydantic.my_models import NewMember
```

What happens if you forget the `return` in your validator? Try it.

## Quiz

1. What are the three questions that good data must pass?
2. A visitor sends `"pages": "412"`. What happens? What about `"pages": "many"`?
3. Why is `extra="forbid"` useful?
4. When does `add_book` run: before or after validation?
5. Does validation prove that the sender is allowed to add a book?
