"""Many visitors, few helper threads, and a helper that says nothing.

Run: uv run python -m lessons.lesson_75_breaker.measure
"""

import time

from app.breaker import Breaker
from lessons.lesson_71_profiling.library import load_test
from lessons.lesson_75_breaker import step1_works, step3_better
from lessons.lesson_75_breaker.library import SilentHelper

if __name__ == "__main__":
    helper = SilentHelper()
    print("only a time limit:", load_test(lambda: step1_works.recommend(helper), 40))
    print("   questions:", helper.asked)
    helper, breaker = SilentHelper(), Breaker(failures=5, rest=1)

    def visit() -> None:
        step3_better.recommend(helper, breaker)
        time.sleep(0.001)  # the page itself also needs a moment

    print("with a breaker:   ", load_test(visit, 40))
    print("   questions:", helper.asked)
