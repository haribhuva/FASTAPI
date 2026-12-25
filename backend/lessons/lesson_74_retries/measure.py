"""Three ways to try again, and the same weak server for all.

The server is away for one second. Then it serves 100 requests each second.

Run: uv run python -m lessons.lesson_74_retries.measure
"""

import random

from lessons.lesson_74_retries.library import WeakServer
from lessons.lesson_74_retries.step3_better import waits

VISITORS = 200


def after_the_break(plan: list[list[float]]) -> int:
    """The largest crowd within a tenth of a second, once the server is back."""
    counts: dict[int, int] = {}
    for one in plan:
        now = 0.0
        for wait in one:
            now += wait
            if now >= 1.0:
                counts[int(now * 10)] = counts.get(int(now * 10), 0) + 1
    return max(counts.values())


if __name__ == "__main__":
    dice = random.Random(74)
    plans = {
        "always 0.5 s": [[0.5] * 5 for _ in range(VISITORS)],
        "doubled": [
            waits(6, first=0.5, dice=lambda low, high: high) for _ in range(VISITORS)
        ],
        "doubled, with chance": [
            waits(6, first=0.5, dice=dice.uniform) for _ in range(VISITORS)
        ],
    }
    for name, plan in plans.items():
        asked, served, _ = WeakServer().play(VISITORS, plan)
        crowd = after_the_break(plan)
        print(f"{name:21} requests {asked:5}  served {served:3}  largest crowd {crowd}")
