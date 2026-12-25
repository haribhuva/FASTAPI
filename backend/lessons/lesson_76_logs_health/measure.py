"""What does a line cost? And how large is it?

Run: uv run python -m lessons.lesson_76_logs_health.measure
"""

import timeit

from lessons.lesson_76_logs_health import step1_works, step3_better
from lessons.lesson_76_logs_health.library import VISITS

if __name__ == "__main__":
    for name, module in (("text", step1_works), ("json", step3_better)):
        needed = timeit.timeit(lambda m=module: m.line(VISITS[0]), number=100_000)
        size = len(module.line(VISITS[0]))
        print(f"{name}: {needed / 100_000 * 1e6:.1f} µs, {size} letters")
