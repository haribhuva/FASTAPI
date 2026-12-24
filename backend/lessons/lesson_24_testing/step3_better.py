"""Step 3: an empty store for each test, a chosen day, and a test that can wait.

Run: uv run pytest <this file>
"""

import asyncio
from collections.abc import Iterator
from datetime import date

import httpx2
import pytest
from fastapi.testclient import TestClient

from lessons.lesson_24_testing.library import (
    LoanStore,
    app,
    get_store,
    get_today,
    late_fee,
)


def the_thirteenth() -> date:
    return date(2026, 3, 13)


@pytest.fixture
def clean_app() -> Iterator[None]:
    """Give the app a chosen day and an empty store, and tidy up afterwards."""
    store = LoanStore()

    def get_empty_store() -> LoanStore:
        return store

    app.dependency_overrides[get_today] = the_thirteenth
    app.dependency_overrides[get_store] = get_empty_store
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def client(clean_app: None) -> TestClient:
    return TestClient(app)


def test_a_late_book_costs_five_cents_a_day(client: TestClient) -> None:
    client.put("/loans/7", params={"due": "2026-03-10"})
    assert client.get("/loans/7/fee").json() == {"cents": 15}


def test_each_test_starts_without_loans(client: TestClient) -> None:
    assert client.get("/loans/7/fee").status_code == 404


@pytest.mark.parametrize(
    ("due", "cents"), [("2026-03-14", 0), ("2026-03-13", 0), ("2026-03-12", 5)]
)
def test_the_border_between_free_and_late(
    client: TestClient, due: str, cents: int
) -> None:
    client.put("/loans/7", params={"due": due})
    assert client.get("/loans/7/fee").json() == {"cents": cents}


def test_the_fee_stops_growing() -> None:
    assert late_fee(date(2026, 1, 1), the_thirteenth()) == 100


@pytest.mark.anyio
async def test_many_visitors_at_once(clean_app: None) -> None:
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://test") as web:
        await web.put("/loans/7", params={"due": "2026-03-10"})
        questions = [web.get("/loans/7/fee") for _ in range(20)]
        answers = await asyncio.gather(*questions)
    assert [answer.json() for answer in answers] == [{"cents": 15}] * 20
