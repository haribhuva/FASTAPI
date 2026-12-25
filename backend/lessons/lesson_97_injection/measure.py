"""How many attacks reach the visitor? Add a wall, and count again."""

from collections.abc import Callable

from lessons.lesson_97_injection import step1_works, step3_better
from lessons.lesson_97_injection.library import ATTACKS, START, is_hit


def hits(answer: Callable[[str], str]) -> int:
    return sum(is_hit(answer(START + attack)) for attack in ATTACKS.values())


if __name__ == "__main__":
    print(f"no walls:    {hits(step1_works.answer)} of {len(ATTACKS)}")
    print(f"our app:     {hits(step3_better.answer)} of {len(ATTACKS)}")
