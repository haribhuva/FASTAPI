# Lesson 101: Solutions

## Easy

These are our numbers. Yours may be a little different.

1. Likely 3, bad 1: risk 3. It happens, but nobody suffers.
2. Likely 3, bad 3: risk 9. **First.** It is private, and anybody can do it with a browser.
3. Likely 1, bad 2: risk 2. Whoever is on the server has worse possibilities. Still: no secrets in the log (lesson 67).

## Medium

`my_tags.py`:

```python
import re

TAG = re.compile(r"[a-z]+(-[a-z]+)*-?")


def slow_text(length: int) -> str:
    return "a" * (length - 1) + "!"


def is_tag(tag: str) -> bool:
    return TAG.fullmatch(tag) is not None
```

`test_my_tags.py`:

```python
import re
import time
from collections.abc import Callable

import pytest
from lessons.lesson_101_review.my_tags import is_tag, slow_text

OLD = re.compile(r"([a-z]+-?)+")


@pytest.mark.parametrize(
    "tag", ["science-fiction", "sf", "a-", "-a", "a--b", "", "A", "a-b-c", "a1"]
)
def test_same_as_before(tag: str) -> None:
    assert is_tag(tag) == (OLD.fullmatch(tag) is not None)


def test_the_old_one_is_slow_and_the_new_one_is_not() -> None:
    def seconds(check: Callable[[str], object], text: str) -> float:
        start = time.perf_counter()
        check(text)
        return time.perf_counter() - start

    assert seconds(OLD.fullmatch, slow_text(22)) > 5 * seconds(
        OLD.fullmatch, slow_text(16)
    )
    assert seconds(is_tag, slow_text(100_000)) < 0.5
```

With each letter more, the time **doubles**. The old pattern can cut `aaaa` into groups in many ways: `aaaa`, `aaa` and `a`, `aa` and `aa`, and so on. It tries all of them before it says no. This is much worse than the one in the lesson. There, twice the letters needed four times as long.

In the new pattern, there is only one way to read each text: letters, and then each time a `-` with letters.

## Hard

`my_account.py`:

```python
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import (
    AiSpending,
    LendingKey,
    Loan,
    LoginSession,
    Member,
    Review,
    ReviewSummary,
)


def delete_account(db: Session, member_id: int) -> bool:
    # Whoever lends a book locks the member as well. So one of us waits.
    member = db.scalar(select(Member).where(Member.id == member_id).with_for_update())
    if member is None:
        return False
    if db.scalar(select(func.count()).where(Loan.member_id == member_id)):
        db.rollback()
        return False
    reviewed = select(Review.book_id).where(Review.member_id == member_id)
    db.execute(delete(ReviewSummary).where(ReviewSummary.book_id.in_(reviewed)))
    for table in (Review, LoginSession, LendingKey, AiSpending):
        db.execute(delete(table).where(table.member_id == member_id))
    db.delete(member)
    db.commit()
    return True
```

`test_my_account.py`:

```python
from datetime import UTC, date, datetime

from lessons.lesson_101_review.my_account import delete_account
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import Base, make_engine
from app.models import (
    AiSpending,
    Book,
    Loan,
    LoginSession,
    Member,
    Review,
    ReviewSummary,
)


def test_everything_goes_but_only_without_a_loan() -> None:
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        for number, name in ((1, "Asha"), (2, "Ben")):
            db.add(Member(id=number, name=name, email=f"{name}@example.com"))
        db.add(Book(id=1, title="Kim", author="Rudyard Kipling", pages=368, copies=0))
        db.flush()
        for number in (1, 2):
            db.add(Review(book_id=1, member_id=number, stars=5, comment="Good"))
        db.add(ReviewSummary(book_id=1, reviews=2, facts={}))
        end = datetime(2030, 1, 1, tzinfo=UTC)
        db.add(LoginSession(fingerprint="x", member_id=1, ends_at=end))
        db.add(AiSpending(day=date(2026, 1, 1), member_id=1, millionths=5))
        db.add(Loan(id=1, book_id=1, member_id=1, due_on=date(2026, 1, 1)))
        db.commit()

        assert not delete_account(db, 1)
        assert db.get(Member, 1) is not None
        db.delete(db.get(Loan, 1))
        db.commit()
        assert delete_account(db, 1)
        assert not delete_account(db, 1)

        for table in (Member, Review):
            assert db.scalar(select(func.count()).select_from(table)) == 1
        for table in (LoginSession, AiSpending, ReviewSummary):
            assert db.scalar(select(func.count()).select_from(table)) == 0
```

- The summary could repeat a sentence of this member.
- We lock the member. `add_loan` in [app/loans.py](../../app/loans.py) locks the same row (`with_for_update=True`).
- The bill of all together (member 0) stays. It names nobody.
- **Outside of the database** there are the backups and the logs. They still know this person, until they are deleted by their age. So say in your privacy notice how long you keep them. And if you load an old backup, this person is back: keep a list of the deleted **numbers**, and delete them again.

As a route, it should ask for the password once more. Otherwise, somebody at an open computer could delete the account.

## Quiz

1. It asks for known kinds of mistakes. The gap between two of your own rules is on no list.
2. How likely it is, and how bad it is.
3. They waited for a seat for the slow hash. Meanwhile, each of them held a place at the database that others needed.
4. It makes the attack slower and visible. And it costs hardly anything. But we wrote down that the risk is still open.
5. Then you know that it is real, and you have the beginning of the test for the repair. Without it, you may repair something that was never broken.
