"""How much can one process do, and how much several? Less than two minutes."""

import asyncio

from app.load_test import Report, Visit, percentile, send_visitors
from lessons.lesson_100_load_test.library import (
    ADDRESS,
    LARGE,
    practice_library,
    running_app,
    try_speed,
    warm_up,
)

SECONDS = 4


def row(name: str, report: Report) -> None:
    waited = percentile(report.all_waited, 95)
    print(
        f"{name:34} {report.wanted:5.0f} {report.served:7.0f} {waited:9.0f}"
        f" {report.failed:7.1%}",
        flush=True,
    )


def main() -> None:
    print(f"{'':34} {'came':>5} {'served':>7} {'p95 in ms':>9} {'failed':>7}")
    with practice_library(LARGE) as engine:
        with running_app(engine):
            warm_up()
            alive = Visit("alive", "/health/live")
            row(
                "the tester itself, nearly no work",
                asyncio.run(send_visitors(ADDRESS, lambda: alive, 200, 3)),
            )
            for speed in (60, 80, 150):
                row("1 process", try_speed(LARGE, speed, SECONDS))
        for processes, speeds in ((2, (120,)), (4, (160, 200))):
            with running_app(engine, processes):
                warm_up()
                for speed in speeds:
                    row(f"{processes} processes", try_speed(LARGE, speed, SECONDS))
        with running_app(engine, door=False):
            warm_up()
            row("1 process, without the door", try_speed(LARGE, 150, 3))


if __name__ == "__main__":
    main()
