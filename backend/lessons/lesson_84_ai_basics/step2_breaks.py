"""Step 2: fluent, and wrong. DO NOT USE IN PRODUCTION."""

import random

from lessons.lesson_84_ai_basics.library import SENTENCES
from lessons.lesson_84_ai_basics.step1_works import NextWord


def invented(how_many: int = 1_000) -> tuple[int, list[str]]:
    """How many of the written sentences did nobody ever write before?"""
    model, dice = NextWord(SENTENCES), random.Random(84)
    written = [model.write("the", dice) for _ in range(how_many)]
    new = [sentence for sentence in written if sentence not in SENTENCES]
    return len(new), new


if __name__ == "__main__":
    count, sentences = invented()
    print(f"{count} of 1000 sentences are in no book. For example:")
    for sentence in sorted(set(sentences), key=lambda one: (len(one), one))[40:44]:
        print(" -", sentence)
