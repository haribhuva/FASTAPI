"""Which repair helped? The same load for all three.

Run: uv run python -m lessons.lesson_71_profiling.measure
"""

import timeit

from lessons.lesson_71_profiling import step1_works, step2_breaks, step3_better
from lessons.lesson_71_profiling.library import LOANS, load_test

if __name__ == "__main__":
    parts = {
        "count_titles": lambda: step1_works.count_titles(LOANS),
        "find_readers": lambda: step1_works.find_readers(LOANS),
        "find_readers, repaired": lambda: step3_better.find_readers(LOANS),
    }
    for name, part in parts.items():
        print(f"{name:24} {timeit.timeit(part, number=50) / 50 * 1000:6.2f} ms")
    for name, module in (
        ("before", step1_works),
        ("guessed", step2_breaks),
        ("measured", step3_better),
    ):
        print(f"{name:9} {load_test(module.report)}")
