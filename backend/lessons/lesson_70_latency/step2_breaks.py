"""Step 2: DO NOT USE IN PRODUCTION. Three ways to lie with correct numbers."""

from statistics import mean

from lessons.lesson_70_latency.library import Answer, PretendServer, ordinary_day
from lessons.lesson_70_latency.step1_works import percentile


def polite_test(answer: Answer, visits: int, every: float) -> list[float]:
    """The mistake: the next visitor comes only after the last one has the answer."""
    waited = []
    now = 0.0
    for _ in range(visits):
        ready = answer(now)
        waited.append(ready - now)
        now = max(now + every, ready)
    return waited


if __name__ == "__main__":
    times = ordinary_day()
    print(f"average of the day:       {mean(times):6.1f} ms")
    near = sum(1 for one in times if abs(one - mean(times)) < 20)
    print(f"visitors near the average: {near} of {len(times)}")

    busy = [20.0] * 990 + [30.0] * 10
    broken = [20.0] * 5 + [2_000.0] * 5
    wrong = (percentile(busy, 99) + percentile(broken, 99)) / 2
    print(f"average of two p99:       {wrong:6.1f} ms")
    print(f"p99 of all visitors:      {percentile(busy + broken, 99):6.1f} ms")

    waited = polite_test(PretendServer().answer, visits=500, every=0.020)
    print(f"polite test, p99:         {percentile(waited, 99) * 1000:6.1f} ms")
    print(f"polite test, over 100 ms: {sum(one > 0.1 for one in waited)} visitor")
