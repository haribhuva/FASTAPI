# Lesson 24: Solutions

## Easy

- **test_a** accepts every fee above zero. One day late costs exactly 5 cents, so write `== 5`.
- **test_b** checks only the status. A wrong fee would be green. Check the fee too, and choose the day with an override.
- **test_c** needs another test, and it needs the real date. Lend the book inside the test, and choose the day.

## Medium

```python
from collections.abc import Iterator
from datetime import date

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_24_testing.library import LoanStore, app, get_store, get_today


def first_of_april() -> date:
    return date(2026, 4, 1)


@pytest.fixture
def client() -> Iterator[TestClient]:
    store = LoanStore()

    def get_empty_store() -> LoanStore:
        return store

    app.dependency_overrides[get_today] = first_of_april
    app.dependency_overrides[get_store] = get_empty_store
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.mark.parametrize(
    ("due", "cents"),
    [
        ("2026-04-01", 0),
        ("2026-03-31", 5),
        ("2026-03-13", 95),
        ("2026-03-12", 100),
        ("2026-03-11", 100),
    ],
)
def test_the_fee_in_april(client: TestClient, due: str, cents: int) -> None:
    client.put("/loans/7", params={"due": due})
    assert client.get("/loans/7/fee").json() == {"cents": cents}
```

19 days cost 95 cents. 20 days cost 100, and 21 days still cost 100. The last line is the important one. Without it, nobody would notice a missing `min`.

A fixture may hand something over with `yield`, as here. The test receives it through its parameter.

## Hard

The tests:

```python
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from lessons.lesson_24_testing.my_library import LoanStore, app, get_store


@pytest.fixture
def client() -> Iterator[TestClient]:
    store = LoanStore()

    def get_empty_store() -> LoanStore:
        return store

    app.dependency_overrides[get_store] = get_empty_store
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_a_returned_book_has_no_fee(client: TestClient) -> None:
    client.put("/loans/7", params={"due": "2026-03-10"})
    assert client.delete("/loans/7").status_code == 204
    assert client.get("/loans/7/fee").status_code == 404


def test_a_book_that_is_not_lent_cannot_come_back(client: TestClient) -> None:
    response = client.delete("/loans/7")
    assert response.status_code == 404
    assert response.json() == {"detail": "This book is not lent"}
```

Before the route exists, both fail with status **405**. That means: "I know this address, but not this method". The address `/loans/7` already exists for `PUT`. A test with `!= 200` would be green now, for
the wrong reason.

The route, at the end of `my_library.py`:

```python
@app.delete("/loans/{book_id}", status_code=204)
async def bring_back(book_id: int, store: Store) -> None:
    if book_id not in store.due:
        raise HTTPException(status_code=404, detail="This book is not lent")
    del store.due[book_id]
```

We do not choose a day here, because these two tests do not depend on it.

## Quiz

1. Prepare, act, check.
2. It cannot run alone. If somebody changes the other test, this one fails without a mistake in the app.
3. After the test, even if the test failed.
4. The function is much faster, and a red test points directly at the rule.
5. Damage the code on purpose. At least one test must turn red.
