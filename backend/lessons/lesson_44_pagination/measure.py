"""The same page, reached with OFFSET and with a cursor.

Run: uv run python -m lessons.lesson_44_pagination.measure
"""

import time
from collections.abc import Callable

from sqlalchemy.orm import Session

from app.practice_database import practice_database
from lessons.lesson_44_pagination.library import fill
from lessons.lesson_44_pagination.step1_works import page_by_number
from lessons.lesson_44_pagination.step3_better import make_cursor, page_after


def middle_ms(job: Callable[[], object], times: int = 21) -> float:
    needed = []
    for _ in range(times):
        start = time.perf_counter()
        job()
        needed.append((time.perf_counter() - start) * 1000)
    return sorted(needed)[times // 2]


def compare(session: Session, number: int) -> tuple[float, float]:
    """Return the times for this page with OFFSET and with a cursor."""
    cursor = None
    if number > 1:
        last = page_by_number(session, number - 1)[-1]
        cursor = make_cursor(last.title, last.id)
    assert page_after(session, cursor)[0] == page_by_number(session, number)
    offset = middle_ms(lambda: page_by_number(session, number))
    return offset, middle_ms(lambda: page_after(session, cursor))


if __name__ == "__main__":
    with practice_database() as engine:
        fill(engine)
        with Session(engine) as session:
            for number in (1, 100, 1_000, 5_000, 10_000):
                offset, cursor = compare(session, number)
                print(f"page {number:6}: OFFSET {offset:7.2f}  cursor {cursor:5.2f} ms")
