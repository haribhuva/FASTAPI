"""Step 2: DO NOT COPY THESE TESTS. All of them are green, and all are bad.

Run: uv run pytest <this file>
"""

from datetime import date, timedelta

from fastapi.testclient import TestClient

from lessons.lesson_24_testing.library import FEE_FOR_EACH_DAY, app, late_fee

DUE = date(2026, 3, 10)
client = TestClient(app)


def test_the_fee_is_a_number() -> None:
    # The mistake: this is green for almost every wrong answer too.
    assert late_fee(DUE, date(2026, 3, 13)) is not None


def test_the_fee_is_calculated() -> None:
    # The mistake: the test repeats the code, so it repeats its mistakes.
    today = date(2026, 3, 13)
    assert late_fee(DUE, today) == (today - DUE).days * FEE_FOR_EACH_DAY


def test_lend_a_book() -> None:
    yesterday = date.today() - timedelta(days=1)
    client.put("/loans/7", params={"due": yesterday.isoformat()})


def test_the_book_is_late() -> None:
    # The mistake: this needs the test above, and it needs the real date.
    assert client.get("/loans/7/fee").json() == {"cents": 5}
