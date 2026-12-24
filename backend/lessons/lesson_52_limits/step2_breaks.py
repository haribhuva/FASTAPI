"""Step 2: DO NOT USE IN PRODUCTION. Four ways around a careless limit."""

from fastapi.testclient import TestClient

from lessons.lesson_52_limits.library import Clock, make_app
from lessons.lesson_52_limits.step1_works import FixedWindow


def who(headers: dict[str, str], address: str) -> str:
    """The mistake: believe what the visitor writes about their own address."""
    return headers.get("X-Forwarded-For", address)


if __name__ == "__main__":
    clock = Clock()
    limiter = FixedWindow(limit=5, seconds=60, clock=clock)
    clock.now = 1_199.0 + 0.9  # just before a new minute begins
    allowed = sum(limiter.allow("asha") for _ in range(5))
    clock.move(0.2)
    allowed += sum(limiter.allow("asha") for _ in range(5))
    print("in 0.2 seconds, Asha got", allowed, "requests through")

    limiter = FixedWindow(limit=5, seconds=60, clock=clock)
    allowed = sum(
        limiter.allow(who({"X-Forwarded-For": f"10.0.0.{n}"}, "203.0.113.7"))
        for n in range(100)
    )
    print("with a new forged address each time:", allowed)

    for n in range(100_000):
        limiter.allow(f"visitor {n}")
    print("remembered visitors:", len(limiter.counts))

    huge = TestClient(make_app()).post("/reviews", json={"text": "a" * 50_000_000})
    print("a review with 50 million letters:", huge.status_code)
