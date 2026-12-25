"""The same attacks again, and what is left to do, the worst first."""

import time

from app.ai_text import without_links
from lessons.lesson_101_review.library import (
    FINDINGS,
    Finding,
    empty_the_shelves,
    practice_app,
)


def worst_first(findings: list[Finding]) -> list[Finding]:
    return sorted(findings, key=lambda one: (-one.risk, one.repaired, one.name))


def main() -> None:
    with practice_app() as visitor:
        accepted, left = empty_the_shelves(visitor, 40)
    print(f"one person, {accepted} members accepted: {left} copies are left")
    start = time.perf_counter()
    without_links("a" * 4_000)
    print(f"a word with 4000 letters: {time.perf_counter() - start:.4f} s")
    print("\nrisk")
    for one in worst_first(FINDINGS):
        state = "repaired" if one.repaired else "OPEN    "
        print(f"{one.risk:4} {state} {one.name}")


if __name__ == "__main__":
    main()
