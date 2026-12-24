"""Step 1: tests in three parts. Run: uv run pytest <this file>"""

from datetime import date

import pytest

from lessons.lesson_24_testing.library import late_fee

DUE = date(2026, 3, 10)


def test_three_days_late_cost_fifteen_cents() -> None:
    today = date(2026, 3, 13)  # prepare

    fee = late_fee(DUE, today)  # act

    assert fee == 15  # check


@pytest.mark.parametrize(
    ("today", "expected"),
    [
        (date(2026, 3, 9), 0),
        (date(2026, 3, 10), 0),
        (date(2026, 3, 11), 5),
        (date(2026, 3, 30), 100),
        (date(2026, 3, 31), 100),
    ],
)
def test_the_borders_of_the_rule(today: date, expected: int) -> None:
    assert late_fee(DUE, today) == expected
