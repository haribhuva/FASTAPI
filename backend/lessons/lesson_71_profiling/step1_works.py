"""Step 1: a report that is correct, and slower than it should be."""

import json

from lessons.lesson_71_profiling.library import LOANS

Loans = list[tuple[str, int]]


def count_titles(loans: Loans) -> dict[str, int]:
    """How often was each book lent?"""
    counts: dict[str, int] = {}
    for title, _ in loans:
        counts[title] = counts.get(title, 0) + 1
    return counts


def find_readers(loans: Loans) -> list[int]:
    """Every member once, in the order of their first loan."""
    readers: list[int] = []
    for _, member in loans:
        if member not in readers:
            readers.append(member)
    return readers


def make_text(counts: dict[str, int], readers: list[int]) -> str:
    return json.dumps({"counts": counts, "readers": readers}, indent=2)


def report(loans: Loans = LOANS) -> str:
    return make_text(count_titles(loans), find_readers(loans))


if __name__ == "__main__":
    print(report()[:60])
    print("letters:", len(report()))
