"""Step 3: visitors come when they want, and we count from that moment."""

from lessons.lesson_70_latency.library import Answer, PretendServer
from lessons.lesson_70_latency.step1_works import percentile


def honest_test(answer: Answer, visits: int, every: float) -> list[float]:
    """Each visitor has a fixed time of arrival, however slow the server is."""
    waited = []
    for number in range(visits):
        arrives = number * every
        waited.append(answer(arrives) - arrives)
    return waited


def describe(times: list[float]) -> dict[str, float]:
    """The numbers to write down. Never one of them alone."""
    return {
        "count": len(times),
        "p50": percentile(times, 50),
        "p95": percentile(times, 95),
        "p99": percentile(times, 99),
        "max": max(times),
    }


if __name__ == "__main__":
    waited = honest_test(PretendServer().answer, visits=500, every=0.020)
    for name, value in describe([one * 1000 for one in waited]).items():
        print(f"{name:5} {value:7.1f}")
    print("over 100 ms:", sum(one > 0.1 for one in waited), "visitors")
