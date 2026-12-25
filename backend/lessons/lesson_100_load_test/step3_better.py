"""Mixed visitors, a full library, a goal, and more visitors until we miss it."""

from collections.abc import Callable
from dataclasses import dataclass

from app.load_test import Report, percentile, show
from lessons.lesson_100_load_test.library import (
    LARGE,
    practice_library,
    running_app,
    try_speed,
    warm_up,
)


@dataclass(frozen=True)
class Goal:
    """Write it down BEFORE the test. Afterwards, every number looks fine."""

    p95: float = 200.0  # milliseconds
    failed: float = 0.001  # one visit in a thousand

    def is_met(self, report: Report) -> bool:
        waited = percentile(report.all_waited, 95)
        return waited <= self.p95 and report.failed <= self.failed


def find_limit(
    try_it: Callable[[float], Report], speeds: list[float], goal: Goal
) -> tuple[float, list[Report]]:
    """Go up until the goal is missed. Return the last good speed (0: none)."""
    good, reports = 0.0, []
    for speed in speeds:
        report = try_it(speed)
        reports.append(report)
        if not goal.is_met(report):
            break
        good = speed
    return good, reports


def main() -> None:
    with practice_library(LARGE) as engine, running_app(engine):
        warm_up()
        show(try_speed(LARGE, 50, 6))
        print()
        good, reports = find_limit(
            lambda speed: try_speed(LARGE, speed, 5), [60, 80, 100, 120], Goal()
        )
    for report in reports:
        waited = percentile(report.all_waited, 95)
        print(f"{report.wanted:.0f} each second: p95 {waited:.0f} ms, ", end="")
        print(f"failed {report.failed:.1%}")
    print(f"one process keeps the goal up to {good:.0f} visits each second")


if __name__ == "__main__":
    main()
