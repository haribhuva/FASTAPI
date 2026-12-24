# Lesson 27: Solutions

## Easy

1. `ROLLBACK`
2. It was taken back. The `UPDATE` ran, but nobody made it final.
3. Write `connection.commit()` at the end of the block, or use `engine.begin()`.

## Medium

`my_returns.py`:

```python
from sqlalchemy import Engine, text

DELETE_LOAN = text("DELETE FROM loans WHERE id = :id RETURNING book_id")
ADD_COPY = text("UPDATE books SET copies = copies + 1 WHERE id = :id")


class LoanNotFoundError(Exception):
    pass


def bring_back(engine: Engine, loan_id: int) -> None:
    with engine.begin() as connection:
        book_id = connection.execute(DELETE_LOAN, {"id": loan_id}).scalar_one_or_none()
        if book_id is None:
            raise LoanNotFoundError
        connection.execute(ADD_COPY, {"id": book_id})
```

`test_my_returns.py`:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine

from lessons.lesson_27_engine.library import copies, fill, make_engine, number_of_loans
from lessons.lesson_27_engine.my_returns import LoanNotFoundError, bring_back
from lessons.lesson_27_engine.step3_better import lend


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = make_engine(tmp_path / "library.db")
    fill(engine)
    yield engine
    engine.dispose()


def test_a_returned_book_is_on_the_shelf_again(engine: Engine) -> None:
    lend(engine, 1, "Asha")
    bring_back(engine, 1)
    with engine.connect() as connection:
        assert copies(connection, 1) == 1
        assert number_of_loans(connection) == 0


def test_a_missing_loan_changes_nothing(engine: Engine) -> None:
    with pytest.raises(LoanNotFoundError):
        bring_back(engine, 99)
    with engine.connect() as connection:
        assert copies(connection, 1) == 1
```

## Hard

`my_journey.py`:

```python
from sqlalchemy import Engine

from lessons.lesson_27_engine.step3_better import (
    TAKE_COPY,
    WRITE_LOAN,
    NoCopyLeftError,
)


def lend_all(engine: Engine, book_ids: list[int], member: str) -> None:
    with engine.begin() as connection:
        for book_id in book_ids:
            taken = connection.execute(TAKE_COPY, {"id": book_id})
            if taken.rowcount == 0:
                raise NoCopyLeftError
            connection.execute(WRITE_LOAN, {"id": book_id, "member": member})
```

`test_my_journey.py` uses the same fixture as above:

```python
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine

from lessons.lesson_27_engine.library import copies, fill, make_engine, number_of_loans
from lessons.lesson_27_engine.my_journey import lend_all
from lessons.lesson_27_engine.step3_better import NoCopyLeftError, lend


@pytest.fixture
def engine(tmp_path: Path) -> Iterator[Engine]:
    engine = make_engine(tmp_path / "library.db")
    fill(engine)
    yield engine
    engine.dispose()


def test_two_books_or_none(engine: Engine) -> None:
    lend(engine, 1, "Asha")  # the only copy of Dune is gone
    with pytest.raises(NoCopyLeftError):
        lend_all(engine, [2, 1], "Ravi")
    with engine.connect() as connection:
        assert copies(connection, 2) == 2
        assert number_of_loans(connection) == 1


def test_both_books(engine: Engine) -> None:
    lend_all(engine, [1, 2], "Ravi")
    with engine.connect() as connection:
        assert number_of_loans(connection) == 2
```

Each call of `lend` has a transaction of its own. After the first call, the first loan is already final. If the second call fails, nobody takes the first one back.

## Quiz

1. One engine. Its pool opens as many connections as are needed at the same time, up to a limit.
2. The changes are taken back, and the connection returns to the pool.
3. Either there is one copy fewer **and** a loan, or neither of them.
4. The email is slow, and holds the connection. And after a rollback, the email has still been sent.
5. A connection that is borrowed without `with`, or a transaction that waits for something slow.
