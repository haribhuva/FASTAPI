# Lesson 81: Solutions

## Easy

1. Yes. One rule, two callers.
2. No. It is a detour.
3. Yes. A function for the question is enough.
4. No. This is no reason.

## Medium

`my_service.py`:

```python
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import Book, Loan


class NoSuchLoanError(Exception):
    """This loan does not exist, or it has ended already."""


def bring_back(db: Session, loan_id: int) -> Book:
    loan = db.get(Loan, loan_id)
    if loan is None:
        raise NoSuchLoanError(loan_id)
    book = db.get_one(Book, loan.book_id)
    book.copies += 1
    db.delete(loan)
    db.flush()
    return book
```

`test_my_service.py`:

```python
import pytest
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import Book, Loan, make_library
from lessons.lesson_81_layers.my_service import NoSuchLoanError, bring_back
from lessons.lesson_81_layers.step3_better import lend_book


def test_the_copy_is_on_the_shelf_again() -> None:
    with Session(make_library()) as db:
        lend_book(db, book_id=1, member_id=7)
        db.commit()
        assert bring_back(db, 1).copies == 1
        with pytest.raises(NoSuchLoanError):
            bring_back(db, 1)
        db.rollback()
        assert db.get(Loan, 1) is not None
        assert db.get(Book, 1).copies == 0
```

With many visitors at once, it would need the locks from lessons 39 and 40.

## Hard

`my_exchange.py`:

```python
from sqlalchemy import Engine
from sqlalchemy.orm import Session

from lessons.lesson_81_layers.library import CannotLendError, make_library
from lessons.lesson_81_layers.my_service import bring_back
from lessons.lesson_81_layers.step3_better import lend_book


def exchange(engine: Engine, loan_id: int, new_book_id: int, member_id: int) -> bool:
    with Session(engine) as db:
        bring_back(db, loan_id)
        try:
            lend_book(db, new_book_id, member_id)
        except CannotLendError:
            return False  # without a commit, the first step is taken back too
        db.commit()
        return True


if __name__ == "__main__":
    engine = make_library()
    with Session(engine) as db:
        lend_book(db, book_id=2, member_id=7)
        lend_book(db, book_id=1, member_id=8)
        db.commit()
    print("Emma for Dune, but Dune is lent:", exchange(engine, 1, 1, 7))
    print("Emma for Kim:", exchange(engine, 1, 3, 7))
```

The first exchange says `False`, and the second one `True`. So after the first one, loan 1 was still there.

If `bring_back` had committed, Dune would be gone already when the second step fails. Both steps belong into **one** transaction, and only the caller knows that.

## Quiz

1. It knows the rules of the library. It does not know HTTP: no request, no status.
2. A night job or a machine has no status 409. The caller decides what to do with the error.
3. The caller may want to do several things together, all or nothing.
4. Good: the same difficult question is needed in several places. Weak: "perhaps we will change the database one day."
5. When you need the same thing for the second time.
