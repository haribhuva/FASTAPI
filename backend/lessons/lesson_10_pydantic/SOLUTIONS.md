# Lesson 10: Solutions

## Easy, medium and hard

```python
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class NewMember(BaseModel):
    name: Annotated[str, Field(min_length=1, max_length=100)]
    age: Annotated[int, Field(ge=5, le=120)]
    city: str = "Chennai"
    phone: str

    @field_validator("phone")
    @classmethod
    def check_phone(cls, value: str) -> str:
        digits = value.replace("-", "").replace(" ", "")
        if len(digits) != 10 or not (digits.isascii() and digits.isdigit()):
            raise ValueError("a phone number must have 10 digits")
        return digits


class NewReview(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    stars: Annotated[int, Field(ge=1, le=5)]
    text: Annotated[str, Field(min_length=10, max_length=2_000)]


if __name__ == "__main__":
    print(NewMember(name="Asha", age=30, phone="98765 43210"))
    try:
        NewMember(name="Ravi", age=200, phone="98765-43210")
    except ValidationError as problem:
        print("Refused:", problem)
    print(NewReview(stars=5, text="  A wonderful story.  "))
```

**Why a highest limit?** Without it, one visitor can send a review with millions of characters. It fills your
memory and your storage, and it makes every page that shows the review slow.

## The tests

```python
import pytest
from pydantic import ValidationError

from lessons.lesson_10_pydantic.my_models import NewMember


def test_a_good_number_is_tidied() -> None:
    member = NewMember(name="Asha", age=30, phone="98765-43210")
    assert member.phone == "9876543210"


@pytest.mark.parametrize("phone", ["98765", "98765abcde", ""])
def test_a_bad_number_is_refused(phone: str) -> None:
    with pytest.raises(ValidationError):
        NewMember(name="Asha", age=30, phone=phone)
```

`@pytest.mark.parametrize` runs the same test once for each value in the list. Three separate tests are just
as good.

If you forget `return digits`, the function gives back `None`, and the phone number is lost. There is **no
error**. The first test catches it, because it checks the value and not only that the member was made.

## Quiz

1. Shape, sense and surprises.
2. `"412"` becomes the number 412, because the meaning is clear. `"many"` is refused with a 422.
3. It refuses fields we did not ask for. So a misspelled name is reported, and not lost quietly.
4. After. If validation fails, `add_book` does not run at all.
5. No. It checks only the data. Whether the sender may do it is a separate question, in Part D.
