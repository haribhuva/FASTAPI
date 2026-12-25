"""DO NOT USE IN PRODUCTION. Two holes that no list has shown us."""

import re
import time

from app.limits import Buckets
from lessons.lesson_101_review.library import empty_the_shelves, practice_app

# The filter for links as it was. Each \S* tries every length, again and again.
OLD_LINK = re.compile(r"\S*(?://\w|\]\(|www\.|\w\.[a-z]{2,}/)\S*", re.IGNORECASE)


def old_without_links(text: str) -> str:
    return OLD_LINK.sub("(link removed)", text)


def seconds_for(letters: int) -> float:
    start = time.perf_counter()
    old_without_links("a" * letters)
    return time.perf_counter() - start


def main() -> None:
    no_limit = Buckets(1_000_000, 1)
    with practice_app(no_limit) as visitor:
        accepted, left = empty_the_shelves(visitor, 40)
    print(f"one person, {accepted} invented members: {left} copies are left")
    for letters in (1_000, 2_000, 4_000):
        print(f"a word with {letters} letters: {seconds_for(letters):.2f} s")


if __name__ == "__main__":
    main()
