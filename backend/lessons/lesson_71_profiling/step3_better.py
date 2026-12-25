"""Step 3: ask the profiler, and repair the part that it names."""

import cProfile
import pstats
from collections.abc import Callable

from lessons.lesson_71_profiling import step1_works
from lessons.lesson_71_profiling.library import LOANS
from lessons.lesson_71_profiling.step1_works import Loans, count_titles, make_text


def find_readers(loans: Loans) -> list[int]:
    # A dictionary finds a key at once, and keeps the order of arrival.
    return list(dict.fromkeys(member for _, member in loans))


def report(loans: Loans = LOANS) -> str:
    return make_text(count_titles(loans), find_readers(loans))


def slowest_parts(work: Callable[[], object], times: int = 20) -> list[str]:
    """Run the work, and return the functions of this lesson, the slowest first."""
    profile = cProfile.Profile()
    profile.enable()
    for _ in range(times):
        work()
    profile.disable()
    found = []
    for (path, _, name), numbers in pstats.Stats(profile).stats.items():
        own_time = numbers[2]
        if "lesson_71" in path or "json" in path:
            found.append((own_time, name))
    return [name for _, name in sorted(found, reverse=True)]


if __name__ == "__main__":
    profile = cProfile.Profile()
    profile.enable()
    for _ in range(20):
        step1_works.report()
    profile.disable()
    pstats.Stats(profile).strip_dirs().sort_stats("tottime").print_stats(5)
    print("same answer:", report() == step1_works.report())
