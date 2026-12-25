"""Step 2: please, only JSON! And then json.loads. DO NOT USE IN PRODUCTION."""

import json
from typing import Any

from pydantic import ValidationError

from lessons.lesson_89_structured.library import ANSWERS
from lessons.lesson_89_structured.step1_works import BookCard


def hope(text: str) -> dict[str, Any]:
    return json.loads(text)


def is_right(text: str) -> bool:
    try:
        BookCard.model_validate_json(text)
    except ValidationError:
        return False
    return True


def count() -> tuple[int, int, int]:
    """Fine, crashed, and the worst ones: accepted although they are wrong."""
    fine = crashed = wrong = 0
    for text in ANSWERS:
        try:
            hope(text)
        except json.JSONDecodeError:
            crashed += 1
            continue
        if is_right(text):
            fine += 1
        else:
            wrong += 1
            print("accepted:", text)
    return fine, crashed, wrong


if __name__ == "__main__":
    fine, crashed, wrong = count()
    print(f"{fine} fine, {crashed} crashed, {wrong} wrong and nobody noticed")
