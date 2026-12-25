"""Work for later, written down in the database (lesson 83)."""

import logging
import random
import time
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, sessionmaker

from app.models import Job, Member
from app.passages import read_book
from app.summaries import sum_up_reviews

logger = logging.getLogger("library.jobs")

Facts = dict[str, Any]

MOST_TRIES = 5
# A worker borrows a job for so long. If it dies, another one may have the job then.
# No job may take longer, or two workers do it.
BORROWED = timedelta(minutes=5)
FIRST_PAUSE = 30  # seconds. It doubles after each failure (lesson 74)


def add_job(db: Session, kind: str, facts: Facts) -> None:
    """Write a job down. The caller commits it, together with the reason for it."""
    db.add(Job(kind=kind, facts=facts, tries=0, run_at=datetime.now(UTC)))


def borrow_job(db: Session, now: datetime) -> Job | None:
    """Take the oldest job that may run now, and count the try before the work.

    So a job that kills its worker does not come back for ever.
    """
    question = (
        select(Job)
        .where(Job.run_at <= now, Job.tries < MOST_TRIES)
        .order_by(Job.run_at, Job.id)
        .limit(1)
        # Another worker is just taking this one? Then do not wait, take the next.
        .with_for_update(skip_locked=True)
    )
    job = db.scalar(question)
    if job is not None:
        job.tries += 1
        job.run_at = now + BORROWED
    db.commit()
    return job


def write_loan_letter(db: Session, facts: Facts) -> None:
    """Tell a member when the book must be back.

    We have no mail service yet, so there is only a line in the log. It does not
    say which book: what people read is private (lesson 67).
    """
    member = db.get(Member, facts["member_id"])
    if member is None:
        return
    # A real mail service would be asked here. Before that, call db.rollback():
    # no transaction may stay open while we wait for somebody else (lesson 46).
    logger.info("letter for member=%s, due on %s", member.id, facts["due_on"])


KINDS: dict[str, Callable[[Session, Facts], None]] = {
    "loan_letter": write_loan_letter,
    "read_book": read_book,
    "sum_up_reviews": sum_up_reviews,
}


def pause_after(tries: int) -> timedelta:
    """Longer and longer, and never the same for all."""
    longest = FIRST_PAUSE * 2 ** (tries - 1)
    return timedelta(seconds=random.uniform(longest / 2, longest))


def work_once(new_session: sessionmaker[Session], now: datetime | None = None) -> bool:
    """Do one job. Return False if there is nothing to do."""
    now = now or datetime.now(UTC)
    with new_session() as db:
        job = borrow_job(db, now)
        if job is None:
            return False
        # After a rollback, SQLAlchemy would ask for the job again. It may be gone.
        number, tries, kind, facts = job.id, job.tries, job.kind, job.facts
        # Only if it is still our try. Perhaps we were too slow, and it was lent again.
        ours = (Job.id == number, Job.tries == tries)
        began = time.monotonic()
        try:
            KINDS[kind](db, facts)
            db.execute(delete(Job).where(*ours))
            db.commit()
        except Exception as error:
            # Whatever went wrong, it must not stop the worker.
            db.rollback()
            what = type(error).__name__
            logger.warning("job %s: try %s: %s", number, tries, what)
            if tries == MOST_TRIES:
                logger.error("job %s: given up. Somebody must look at it", number)
            needed = timedelta(seconds=time.monotonic() - began)
            later = now + needed + pause_after(tries)
            db.execute(update(Job).where(*ours).values(run_at=later))
            db.commit()
    return True
