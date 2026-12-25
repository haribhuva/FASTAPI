"""Step 2: DO NOT USE IN PRODUCTION. Somebody guessed, and repaired the wrong part."""

import json
from collections import Counter

from lessons.lesson_71_profiling.library import LOANS
from lessons.lesson_71_profiling.step1_works import Loans, find_readers


def report(loans: Loans = LOANS) -> str:
    """ "Counting is surely slow, and the spaces in the text too." Is that true?"""
    counts = Counter(title for title, _ in loans)
    answer = {"counts": counts, "readers": find_readers(loans)}
    return json.dumps(answer, separators=(",", ":"))


if __name__ == "__main__":
    print("letters:", len(report()))
