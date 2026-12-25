# Lesson 83: Solutions

## Easy

1. During the visit. The visitor needs the answer now.
2. A job. It must not get lost.
3. A background task. If one is missing, nothing bad happens.
4. A job. It takes long, and it should survive a restart. But look out: it must be done within five minutes, or be cut into several jobs.
5. A job. This letter warns the owner of the account.

## Medium

`my_watch.py`:

```python
from datetime import datetime

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.jobs import MOST_TRIES
from app.models import Job


def look(db: Session, now: datetime) -> dict[str, float]:
    ready = (Job.run_at <= now, Job.tries < MOST_TRIES)
    waiting, since = db.execute(
        select(func.count(), func.min(Job.run_at)).where(*ready)
    ).one()
    given_up = db.scalar(
        select(func.count()).where(Job.run_at <= now, Job.tries >= MOST_TRIES)
    )
    oldest = (now - since).total_seconds() if since else 0
    return {"waiting": waiting, "oldest": oldest, "given_up": given_up}
```

`test_my_watch.py`:

```python
from datetime import UTC, datetime, timedelta

from sqlalchemy import update

from app.jobs import MOST_TRIES
from app.models import Job
from lessons.lesson_83_queues.library import practice_jobs
from lessons.lesson_83_queues.my_watch import look


def test_the_numbers_of_the_queue() -> None:
    with practice_jobs(5) as new_session, new_session() as db:
        now = datetime.now(UTC) + timedelta(minutes=1)
        db.execute(update(Job).where(Job.id == 1).values(tries=MOST_TRIES))
        db.execute(
            update(Job).where(Job.id == 2).values(run_at=now + timedelta(hours=1))
        )
        numbers = look(db, now)
    assert (numbers["waiting"], numbers["given_up"]) == (3, 1)
    assert 59 < numbers["oldest"] < 65
```

`given_up` should be 0, always. It is a good number for an alarm (lesson 77).

## Hard

`my_reminders.py`:

```python
from datetime import date

from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.jobs import add_job


class MyBase(DeclarativeBase):
    pass


class Reminder(MyBase):
    __tablename__ = "reminders"
    loan_id: Mapped[int] = mapped_column(primary_key=True)
    day: Mapped[date] = mapped_column(primary_key=True)


def remind(db: Session, loan_ids: list[int], day: date) -> int:
    new = 0
    for loan_id in sorted(loan_ids):  # all in the same order (lesson 40)
        row = insert(Reminder).values(loan_id=loan_id, day=day)
        new_row = row.on_conflict_do_nothing().returning(Reminder.loan_id)
        if db.scalar(new_row) is not None:
            add_job(db, "reminder", {"loan_id": loan_id})
            new += 1
    db.commit()
    return new
```

`test_my_reminders.py`:

```python
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from sqlalchemy import func, select

from app.models import Job
from lessons.lesson_83_queues.library import practice_jobs
from lessons.lesson_83_queues.my_reminders import MyBase, remind


def test_three_copies_and_one_reminder() -> None:
    with practice_jobs(0) as new_session:
        MyBase.metadata.create_all(new_session.kw["bind"])

        def copy(_: int) -> int:
            with new_session() as db:
                return remind(db, list(range(1, 21)), date(2026, 3, 1))

        with ThreadPoolExecutor(3) as pool:
            assert sum(pool.map(copy, range(3))) == 20
        with new_session() as db:
            assert db.scalar(select(func.count()).select_from(Job)) == 20
```

`returning` gives back the row only if it is really new. (`rowcount` is no help here. For such an `insert`, SQLAlchemy may answer -1, which means "I do not know".)

There are 20 jobs. The primary key decides who was first. The other two copies wait for a moment, and then see that the row is there.

And if the first copy dies in the middle? Then its transaction is taken back, with all rows and jobs, and another copy adds them. That is better than the solution with Redis in lesson 82.

## Quiz

1. Can the order get lost? Can two workers take the same job? What if a worker dies?
2. It leaves out rows that somebody else has locked, instead of waiting for them.
3. So there is never a loan without a letter, and never a letter without a loan.
4. The worker may die after sending, and before it deletes the job.
5. The common transaction, the foreign key, and the certainty that a call arrives. It also becomes slower.
